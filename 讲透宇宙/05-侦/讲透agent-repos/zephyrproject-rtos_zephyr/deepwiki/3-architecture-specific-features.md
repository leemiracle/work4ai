<!-- source: DeepWiki mcp.deepwiki.com · repo zephyrproject-rtos/zephyr · page 3 Architecture-Specific Features · fetched 2026-11-19 -->

# Architecture-Specific Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/Kconfig](arch/Kconfig)
- [arch/arc/core/fault.c](arch/arc/core/fault.c)
- [arch/arc/core/mpu/arc_core_mpu.c](arch/arc/core/mpu/arc_core_mpu.c)
- [arch/arc/core/smp.c](arch/arc/core/smp.c)
- [arch/arc/core/timestamp.c](arch/arc/core/timestamp.c)
- [arch/arc/core/tls.c](arch/arc/core/tls.c)
- [arch/arc/include/swap_macros.h](arch/arc/include/swap_macros.h)
- [arch/arm/Kconfig](arch/arm/Kconfig)
- [arch/arm/core/CMakeLists.txt](arch/arm/core/CMakeLists.txt)
- [arch/arm/core/Kconfig](arch/arm/core/Kconfig)
- [arch/arm/core/arm9/Kconfig](arch/arm/core/arm9/Kconfig)
- [arch/arm/core/cortex_a_r/thread.c](arch/arm/core/cortex_a_r/thread.c)
- [arch/arm/core/cortex_m/CMakeLists.txt](arch/arm/core/cortex_m/CMakeLists.txt)
- [arch/arm/core/cortex_m/Kconfig](arch/arm/core/cortex_m/Kconfig)
- [arch/arm/core/cortex_m/arm-m-switch.c](arch/arm/core/cortex_m/arm-m-switch.c)
- [arch/arm/core/cortex_m/coredump.c](arch/arm/core/cortex_m/coredump.c)
- [arch/arm/core/cortex_m/fault.c](arch/arm/core/cortex_m/fault.c)
- [arch/arm/core/cortex_m/fault_s.S](arch/arm/core/cortex_m/fault_s.S)
- [arch/arm/core/cortex_m/svc.S](arch/arm/core/cortex_m/svc.S)
- [arch/arm/core/cortex_m/swap_helper.S](arch/arm/core/cortex_m/swap_helper.S)
- [arch/arm/core/cortex_m/thread.c](arch/arm/core/cortex_m/thread.c)
- [arch/arm/core/cortex_m/vector_table.S](arch/arm/core/cortex_m/vector_table.S)
- [arch/arm/core/elf.c](arch/arm/core/elf.c)
- [arch/arm/core/fatal.c](arch/arm/core/fatal.c)
- [arch/arm/core/mmu/Kconfig](arch/arm/core/mmu/Kconfig)
- [arch/arm/core/mpu/arm_core_mpu.c](arch/arm/core/mpu/arm_core_mpu.c)
- [arch/arm/core/offsets/offsets_aarch32.c](arch/arm/core/offsets/offsets_aarch32.c)
- [arch/arm/core/stacktrace.c](arch/arm/core/stacktrace.c)
- [arch/arm/core/tls.c](arch/arm/core/tls.c)
- [arch/arm/core/userspace.S](arch/arm/core/userspace.S)
- [arch/arm/include/cortex_m/kernel_arch_func.h](arch/arm/include/cortex_m/kernel_arch_func.h)
- [arch/arm64/core/fpu.c](arch/arm64/core/fpu.c)
- [arch/riscv/Kconfig](arch/riscv/Kconfig)
- [arch/riscv/core/fatal.c](arch/riscv/core/fatal.c)
- [arch/riscv/core/fpu.c](arch/riscv/core/fpu.c)
- [arch/riscv/core/isr.S](arch/riscv/core/isr.S)
- [arch/riscv/core/pmp.S](arch/riscv/core/pmp.S)
- [arch/riscv/core/pmp.c](arch/riscv/core/pmp.c)
- [arch/riscv/core/reset.S](arch/riscv/core/reset.S)
- [arch/riscv/core/smp.c](arch/riscv/core/smp.c)
- [arch/riscv/core/switch.S](arch/riscv/core/switch.S)
- [arch/riscv/core/thread.c](arch/riscv/core/thread.c)
- [arch/riscv/core/tls.c](arch/riscv/core/tls.c)
- [arch/riscv/include/kernel_arch_func.h](arch/riscv/include/kernel_arch_func.h)
- [arch/xtensa/Kconfig](arch/xtensa/Kconfig)
- [arch/xtensa/core/CMakeLists.txt](arch/xtensa/core/CMakeLists.txt)
- [arch/xtensa/core/fatal.c](arch/xtensa/core/fatal.c)
- [arch/xtensa/core/gen_zsr.py](arch/xtensa/core/gen_zsr.py)
- [arch/xtensa/core/mpu/mpu_core.c](arch/xtensa/core/mpu/mpu_core.c)
- [arch/xtensa/core/mpu/mpu_regions.c](arch/xtensa/core/mpu/mpu_regions.c)
- [arch/xtensa/core/vector_handlers.c](arch/xtensa/core/vector_handlers.c)
- [arch/xtensa/core/xtensa_asm2_util.S](arch/xtensa/core/xtensa_asm2_util.S)
- [arch/xtensa/core/xtensa_backtrace.c](arch/xtensa/core/xtensa_backtrace.c)
- [arch/xtensa/include/xtensa_exc.h](arch/xtensa/include/xtensa_exc.h)
- [cmake/compiler/compiler_flags_template.cmake](cmake/compiler/compiler_flags_template.cmake)
- [cmake/compiler/gcc/compiler_flags.cmake](cmake/compiler/gcc/compiler_flags.cmake)
- [cmake/linker_script/common/thread-local-storage.cmake](cmake/linker_script/common/thread-local-storage.cmake)
- [doc/kernel/services/smp/smp.rst](doc/kernel/services/smp/smp.rst)
- [doc/releases/migration-guide-4.5.rst](doc/releases/migration-guide-4.5.rst)
- [doc/releases/release-notes-4.5.rst](doc/releases/release-notes-4.5.rst)
- [doc/services/connectivity/networking/net_config_guide.rst](doc/services/connectivity/networking/net_config_guide.rst)
- [drivers/audio/Kconfig.dmic_infineon](drivers/audio/Kconfig.dmic_infineon)
- [drivers/audio/dmic_ambiq_pdm.c](drivers/audio/dmic_ambiq_pdm.c)
- [drivers/audio/dmic_infineon.c](drivers/audio/dmic_infineon.c)
- [drivers/audio/dmic_mcux.c](drivers/audio/dmic_mcux.c)
- [drivers/audio/dmic_nrfx_pdm.c](drivers/audio/dmic_nrfx_pdm.c)
- [drivers/audio/dmic_nxp_micfil.c](drivers/audio/dmic_nxp_micfil.c)
- [drivers/serial/Kconfig.virtio_console](drivers/serial/Kconfig.virtio_console)
- [drivers/video/ov767x.c](drivers/video/ov767x.c)
- [dts/bindings/video/ovti,ov7670.yaml](dts/bindings/video/ovti,ov7670.yaml)
- [dts/bindings/video/ovti,ov7675.yaml](dts/bindings/video/ovti,ov7675.yaml)
- [include/zephyr/arch/arm/arm-m-switch.h](include/zephyr/arch/arm/arm-m-switch.h)
- [include/zephyr/arch/arm/thread.h](include/zephyr/arch/arm/thread.h)
- [include/zephyr/arch/riscv/arch.h](include/zephyr/arch/riscv/arch.h)
- [include/zephyr/arch/riscv/csr.h](include/zephyr/arch/riscv/csr.h)
- [include/zephyr/arch/riscv/icsr.h](include/zephyr/arch/riscv/icsr.h)
- [include/zephyr/arch/xtensa/atomic_xtensa.h](include/zephyr/arch/xtensa/atomic_xtensa.h)
- [include/zephyr/arch/xtensa/mpu.h](include/zephyr/arch/xtensa/mpu.h)
- [include/zephyr/audio/dmic.h](include/zephyr/audio/dmic.h)
- [include/zephyr/linker/linker-defs.h](include/zephyr/linker/linker-defs.h)
- [include/zephyr/linker/thread-local-storage.ld](include/zephyr/linker/thread-local-storage.ld)
- [include/zephyr/llext/llext.h](include/zephyr/llext/llext.h)
- [include/zephyr/llext/llext_internal.h](include/zephyr/llext/llext_internal.h)
- [include/zephyr/llext/loader.h](include/zephyr/llext/loader.h)
- [kernel/Kconfig](kernel/Kconfig)
- [kernel/compiler_stack_protect.c](kernel/compiler_stack_protect.c)
- [kernel/include/kernel_tls.h](kernel/include/kernel_tls.h)
- [kernel/init.c](kernel/init.c)
- [kernel/usage.c](kernel/usage.c)
- [kernel/userspace/Kconfig](kernel/userspace/Kconfig)
- [kernel/userspace/Kconfig.mem_domain](kernel/userspace/Kconfig.mem_domain)
- [lib/os/Kconfig](lib/os/Kconfig)
- [lib/os/Kconfig.atomics](lib/os/Kconfig.atomics)
- [lib/os/atomic_c.c](lib/os/atomic_c.c)
- [lib/os/boot_args.c](lib/os/boot_args.c)
- [lib/os/boot_banner.c](lib/os/boot_banner.c)
- [samples/subsys/llext/modules/prj.conf](samples/subsys/llext/modules/prj.conf)
- [scripts/build/gen_relocate_app.py](scripts/build/gen_relocate_app.py)
- [scripts/coredump/gdbstubs/arch/arm_cortex_m.py](scripts/coredump/gdbstubs/arch/arm_cortex_m.py)
- [soc/cdns/sample_controller32/include/xtensa-sample-controller32.ld](soc/cdns/sample_controller32/include/xtensa-sample-controller32.ld)
- [soc/cdns/sample_controller32/mpu.c](soc/cdns/sample_controller32/mpu.c)
- [subsys/debug/thread_info.c](subsys/debug/thread_info.c)
- [subsys/llext/buf_loader.c](subsys/llext/buf_loader.c)
- [subsys/llext/llext.c](subsys/llext/llext.c)
- [subsys/llext/llext_link.c](subsys/llext/llext_link.c)
- [subsys/llext/llext_load.c](subsys/llext/llext_load.c)
- [subsys/llext/llext_mem.c](subsys/llext/llext_mem.c)
- [tests/benchmarks/sched_queues/testcase.yaml](tests/benchmarks/sched_queues/testcase.yaml)
- [tests/misc/check_init_priorities/validate_check_init_priorities_output.py](tests/misc/check_init_priorities/validate_check_init_priorities_output.py)
- [tests/subsys/llext/CMakeLists.txt](tests/subsys/llext/CMakeLists.txt)
- [tests/subsys/openthread/prj.conf](tests/subsys/openthread/prj.conf)

</details>



## Purpose and Scope

This page documents the architecture-specific features and implementations in Zephyr RTOS. It covers how Zephyr abstracts and implements low-level CPU architecture functionality across different processor architectures, including memory management, interrupt handling, context switching, and hardware initialization.

This page provides a high-level overview of architecture-specific features. For detailed information about specific architectures:
- For Xtensa MMU and context switching details, see [Xtensa MMU and Context Switching](#3.1)
- For RISC-V Bouffalolab SoC support, see [RISC-V SoC Support (Bouffalolab)](#3.2)
- For ARM Cortex-M integration, see [ARM Cortex-M Integration](#3.3)

For build system integration of architecture-specific code, see [CMake Build System](#2.1).

---

## Architecture Abstraction Model

Zephyr implements a layered architecture abstraction model that separates portable kernel code from architecture-specific implementations. The architecture layer provides standardized interfaces to the kernel while allowing each architecture to implement features according to its hardware capabilities.

### Architecture Layer Organization

```mermaid
graph TB
    subgraph "Portable Kernel Layer"
        KERNEL["Kernel Core<br/>kernel/"]
        THREADS["Thread Scheduler"]
        SYNC["Synchronization<br/>Primitives"]
        MM_CORE["Memory Management<br/>Core"]
    end
    
    subgraph "Architecture Interface Layer"
        ARCH_API["Architecture API<br/>include/zephyr/arch/*/arch.h"]
        ARCH_TYPES["Architecture Types<br/>arch.h, structs.h"]
        SWAP["Context Switch API<br/>arch_switch()"]
        EXCEPT["Exception Handling<br/>arch_exception_*()"]
    end
    
    subgraph "Xtensa Implementation"
        XTENSA_CORE["arch/xtensa/core/"]
        XTENSA_MPU["mpu_core.c<br/>Xtensa MPU Driver"]
        XTENSA_SWITCH["xtensa_asm2_util.S<br/>xtensa_switch"]
        XTENSA_VECTOR["vector_handlers.c<br/>Exception Handlers"]
    end
    
    subgraph "RISC-V Implementation"
        RISCV_CORE["arch/riscv/core/"]
        RISCV_PMP["pmp.c<br/>Physical Memory Protection"]
        RISCV_ISR["isr.S<br/>_isr_wrapper"]
        RISCV_SOC["soc/bflb/bl*x/<br/>SoC Init"]
    end
    
    subgraph "ARM Implementation"
        ARM_CORE["arch/arm/core/"]
        ARM_SWITCH["arm-m-switch.c<br/>Context Switch Logic"]
        ARM_MPU["MPU Configuration"]
        ARM_NVIC["NVIC/CLIC<br/>Interrupt Controller"]
    end
    
    KERNEL --> ARCH_API
    THREADS --> SWAP
    SYNC --> EXCEPT
    MM_CORE --> ARCH_API
    
    ARCH_API --> XTENSA_CORE
    SWAP --> XTENSA_SWITCH
    EXCEPT --> XTENSA_VECTOR
    ARCH_API --> XTENSA_MPU
    
    ARCH_API --> RISCV_CORE
    RISCV_CORE --> RISCV_PMP
    RISCV_CORE --> RISCV_ISR
    RISCV_CORE --> RISCV_SOC
    
    ARCH_API --> ARM_CORE
    ARM_CORE --> ARM_SWITCH
    ARM_CORE --> ARM_MPU
    ARM_CORE --> ARM_NVIC
```

**Sources:** [arch/Kconfig:147-163](), [arch/riscv/core/pmp.c:1-41](), [arch/xtensa/core/mpu/mpu_core.c:1-35](), [arch/arm/core/cortex_m/arm-m-switch.c:1-135]()

---

## Architecture Feature Comparison

The following table summarizes key architectural features across the main architectures supported by Zephyr:

| Feature | Xtensa | RISC-V | ARM Cortex-M |
|---------|--------|--------|--------------|
| **Memory Protection** | MMU or MPU | PMP (Physical Memory Protection) | MPU (Memory Protection Unit) |
| **Context Switch** | Register windows spill/fill | Standard register save | NVIC with hardware/software stack frames |
| **Userspace Support** | Supported via MMU/MPU | Supported via PMP | Supported via MPU |
| **Stack Guard** | Supported | Supported (PMP/Custom) | Supported (MPU/SPLIM) |
| **FPU Support** | Optional HiFi DSP | Optional (F/D extensions) | Optional (FPv4/FPv5) |
| **Address Space** | 32-bit | 32/64-bit | 32-bit |

**Sources:** [arch/Kconfig:31-62](), [arch/Kconfig:121-146](), [arch/Kconfig:147-163](), [arch/arm/core/Kconfig:15-39]()

---

## Memory Management Architecture

### RISC-V PMP (Physical Memory Protection)
RISC-V architectures use PMP to manage memory access. PMP slots are configured in memory to avoid frequent CSR read-modify-write cycles, using a shadow copy in RAM for efficiency [arch/riscv/core/pmp.c:14-21]().

```mermaid
graph TD
    subgraph "PMP Configuration"
        PMP_CFG["pmpcfgX CSRs"]
        PMP_ADDR["pmpaddrX CSRs"]
    end
    
    subgraph "Address Matching Modes"
        TOR["TOR (Top of Range)"]
        NA4["NA4 (Naturally Aligned 4-byte)"]
        NAPOT["NAPOT (Naturally Aligned Power-of-Two)"]
    end
    
    subgraph "Protection"
        R["Read (PMP_R)"]
        W["Write (PMP_W)"]
        X["Execute (PMP_X)"]
        L["Lock (PMP_L)"]
    end
    
    PMP_CFG --> TOR
    PMP_CFG --> NA4
    PMP_CFG --> NAPOT
    
    PMP_CFG --> R
    PMP_CFG --> W
    PMP_CFG --> X
    PMP_CFG --> L
```

**Sources:** [arch/riscv/core/pmp.c:8-108](), [arch/riscv/Kconfig:135-140]()

### Xtensa MPU Architecture
The Xtensa MPU implementation manages foreground and background maps. Each MPU region is described by two entries representing start and end boundaries [arch/xtensa/core/mpu/mpu_core.c:43-53]().

**Key Components:**
- **`xtensa_mpu_map_fg_kernel`**: Foreground map for kernel mode [arch/xtensa/core/mpu/mpu_core.c:32]().
- **`xtensa_mpu_lock`**: Spinlock ensuring atomic MPU region updates [arch/xtensa/core/mpu/mpu_core.c:35]().

**Sources:** [arch/xtensa/core/mpu/mpu_core.c:31-74](), [arch/Kconfig:159-160]()

---

## Interrupt and Exception Handling

### RISC-V Exception Wrapper
The `_isr_wrapper` serves as the generic entry point for all exceptions, interrupts, and faults [arch/riscv/core/isr.S:171]().

```mermaid
graph TB
    TRAP["Trap Entry (_isr_wrapper)"]
    
    subgraph "Context Save"
        USER_CHECK{"From User?"}
        SW_STACK["Switch to Privileged Stack"]
        SAVE_ESF["Save Caller-Saved (ESF)"]
    end
    
    subgraph "Dispatch"
        SOC_HAND["__soc_handle_irq"]
        ISR_TABLE["_sw_isr_table lookup"]
        EXEC["Execute ISR"]
    end
    
    TRAP --> USER_CHECK
    USER_CHECK -- Yes --> SW_STACK
    SW_STACK --> SAVE_ESF
    USER_CHECK -- No --> SAVE_ESF
    
    SAVE_ESF --> SOC_HAND
    SOC_HAND --> ISR_TABLE
    ISR_TABLE --> EXEC
```

**Sources:** [arch/riscv/core/isr.S:171-216](), [arch/riscv/Kconfig:141-160]()

### ARM Cortex-M Exception Exit
ARM Cortex-M uses a "tail-fixup" logic to defer context switching until the very last moment of interrupt exit, optimizing latency [include/zephyr/arch/arm/arm-m-switch.h:159-165]().

**Sources:** [include/zephyr/arch/arm/arm-m-switch.h:156-175](), [arch/arm/core/cortex_m/arm-m-switch.c:179-190]()

---

## Context Switching Mechanisms

### ARM Cortex-M `CONFIG_USE_SWITCH`
When `CONFIG_USE_SWITCH` is enabled, Zephyr uses a unified frame approach to manage transitions between thread contexts and hardware exception frames [arch/arm/core/cortex_m/arm-m-switch.c:57-80]().

| Frame Type | Description |
|------------|-------------|
| `hw_frame_base` | Standard hardware-pushed frame (r0-r3, r12, lr, pc, xpsr) [arch/arm/core/cortex_m/arm-m-switch.c:8-14]() |
| `synth_frame` | Minimal hardware frame + r4-r11 for switch Hand-off [arch/arm/core/cortex_m/arm-m-switch.c:39-43]() |
| `switch_frame` | Zephyr's custom frame for suspended threads [arch/arm/core/cortex_m/arm-m-switch.c:46-54]() |

**Sources:** [arch/arm/core/cortex_m/arm-m-switch.c:7-97](), [include/zephyr/arch/arm/arm-m-switch.h:49-70]()

---

## Architecture-Specific Configuration

Architecture selection is performed at the Kconfig level, which then triggers the selection of architecture-specific capabilities.

- **Xtensa**: Selects `USE_SWITCH`, `ARCH_HAS_DIRECTED_IPIS`, and `ARCH_HAS_USERSPACE` if MMU/MPU is present [arch/Kconfig:147-160]().
- **RISC-V**: Selects `ARCH_HAS_CODE_DATA_RELOCATION` and `ARCH_SUPPORTS_COREDUMP` [arch/Kconfig:121-132]().
- **ARM**: Selects `ARCH_SUPPORTS_COREDUMP` and `GEN_PRIV_STACKS` for Cortex-M [arch/Kconfig:31-40]().

**Sources:** [arch/Kconfig:21-188](), [kernel/Kconfig:12-30]()

For detailed information about specific architectures, see the child pages:
- [Xtensa MMU and Context Switching](#3.1)
- [RISC-V SoC Support (Bouffalolab)](#3.2)
- [ARM Cortex-M Integration](#3.3)

---

