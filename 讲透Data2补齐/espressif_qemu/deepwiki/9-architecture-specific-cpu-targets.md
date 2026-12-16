<!-- source: DeepWiki mcp.deepwiki.com · repo espressif/qemu · page 9 Architecture-Specific CPU Targets · fetched 2026-11-24 -->

# Architecture-Specific CPU Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [accel/kvm/kvm-all.c](accel/kvm/kvm-all.c)
- [accel/kvm/kvm-cpus.h](accel/kvm/kvm-cpus.h)
- [accel/kvm/meson.build](accel/kvm/meson.build)
- [accel/kvm/trace-events](accel/kvm/trace-events)
- [accel/stubs/kvm-stub.c](accel/stubs/kvm-stub.c)
- [docs/system/arm/emulation.rst](docs/system/arm/emulation.rst)
- [docs/system/i386/hyperv.rst](docs/system/i386/hyperv.rst)
- [hw/arm/armv7m.c](hw/arm/armv7m.c)
- [hw/i386/kvm/clock.c](hw/i386/kvm/clock.c)
- [hw/intc/armv7m_nvic.c](hw/intc/armv7m_nvic.c)
- [hw/misc/armv7m_ras.c](hw/misc/armv7m_ras.c)
- [hw/ppc/spapr_vhyp_mmu.c](hw/ppc/spapr_vhyp_mmu.c)
- [include/hw/arm/armv7m.h](include/hw/arm/armv7m.h)
- [include/hw/intc/armv7m_nvic.h](include/hw/intc/armv7m_nvic.h)
- [include/hw/misc/armv7m_ras.h](include/hw/misc/armv7m_ras.h)
- [include/hw/ppc/openpic_kvm.h](include/hw/ppc/openpic_kvm.h)
- [include/sysemu/kvm.h](include/sysemu/kvm.h)
- [include/sysemu/kvm_int.h](include/sysemu/kvm_int.h)
- [target/arm/cpregs.h](target/arm/cpregs.h)
- [target/arm/cpu-features.h](target/arm/cpu-features.h)
- [target/arm/cpu-param.h](target/arm/cpu-param.h)
- [target/arm/cpu.c](target/arm/cpu.c)
- [target/arm/cpu.h](target/arm/cpu.h)
- [target/arm/cpu64.c](target/arm/cpu64.c)
- [target/arm/debug_helper.c](target/arm/debug_helper.c)
- [target/arm/helper.c](target/arm/helper.c)
- [target/arm/helper.h](target/arm/helper.h)
- [target/arm/internals.h](target/arm/internals.h)
- [target/arm/kvm-consts.h](target/arm/kvm-consts.h)
- [target/arm/kvm.c](target/arm/kvm.c)
- [target/arm/kvm_arm.h](target/arm/kvm_arm.h)
- [target/arm/machine.c](target/arm/machine.c)
- [target/arm/meson.build](target/arm/meson.build)
- [target/arm/ptw.c](target/arm/ptw.c)
- [target/arm/syndrome.h](target/arm/syndrome.h)
- [target/arm/tcg/cpu-v7m.c](target/arm/tcg/cpu-v7m.c)
- [target/arm/tcg/cpu32.c](target/arm/tcg/cpu32.c)
- [target/arm/tcg/cpu64.c](target/arm/tcg/cpu64.c)
- [target/arm/tcg/meson.build](target/arm/tcg/meson.build)
- [target/arm/tcg/pauth_helper.c](target/arm/tcg/pauth_helper.c)
- [target/arm/trace-events](target/arm/trace-events)
- [target/arm/vfp_helper.c](target/arm/vfp_helper.c)
- [target/i386/cpu.c](target/i386/cpu.c)
- [target/i386/cpu.h](target/i386/cpu.h)
- [target/i386/helper.c](target/i386/helper.c)
- [target/i386/kvm/hyperv-proto.h](target/i386/kvm/hyperv-proto.h)
- [target/i386/kvm/kvm.c](target/i386/kvm/kvm.c)
- [target/i386/kvm/kvm_i386.h](target/i386/kvm/kvm_i386.h)
- [target/i386/kvm/meson.build](target/i386/kvm/meson.build)
- [target/i386/machine.c](target/i386/machine.c)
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
- [target/ppc/ppc-qmp-cmds.c](target/ppc/ppc-qmp-cmds.c)
- [target/ppc/spr_common.h](target/ppc/spr_common.h)
- [target/ppc/translate.c](target/ppc/translate.c)
- [target/ppc/translate/branch-impl.c.inc](target/ppc/translate/branch-impl.c.inc)
- [target/ppc/translate/dfp-impl.c.inc](target/ppc/translate/dfp-impl.c.inc)
- [target/ppc/translate/fixedpoint-impl.c.inc](target/ppc/translate/fixedpoint-impl.c.inc)
- [target/ppc/translate/fp-impl.c.inc](target/ppc/translate/fp-impl.c.inc)
- [target/ppc/translate/fp-ops.c.inc](target/ppc/translate/fp-ops.c.inc)
- [target/ppc/translate/spe-impl.c.inc](target/ppc/translate/spe-impl.c.inc)
- [target/ppc/translate/storage-ctrl-impl.c.inc](target/ppc/translate/storage-ctrl-impl.c.inc)
- [target/ppc/translate/vmx-impl.c.inc](target/ppc/translate/vmx-impl.c.inc)
- [target/ppc/translate/vmx-ops.c.inc](target/ppc/translate/vmx-ops.c.inc)
- [target/ppc/translate/vsx-impl.c.inc](target/ppc/translate/vsx-impl.c.inc)
- [target/ppc/translate/vsx-ops.c.inc](target/ppc/translate/vsx-ops.c.inc)
- [tests/tcg/i386/test-i386-fbstp.c](tests/tcg/i386/test-i386-fbstp.c)
- [tests/tcg/i386/test-i386-fpatan.c](tests/tcg/i386/test-i386-fpatan.c)
- [tests/tcg/i386/test-i386-fscale.c](tests/tcg/i386/test-i386-fscale.c)
- [tests/tcg/i386/test-i386-fyl2x.c](tests/tcg/i386/test-i386-fyl2x.c)

</details>



QEMU's design allows it to emulate a wide variety of guest CPU architectures by separating the front-end (guest instruction translation) from the back-end (host code generation). Each architecture target implements a set of mandatory structures and functions that define the CPU's state, instruction set, and memory management behavior.

In the Espressif QEMU fork, while the primary focus is on **Xtensa** (for ESP32/S3) and **RISC-V** (for ESP32-C3), the codebase maintains full support for upstream QEMU targets like ARM, x86, and PowerPC.

### CPU Target Architecture

Every CPU target in QEMU follows a common pattern:
1.  **State Definition**: A structure (e.g., `CPUArmState`, `CPUX86State`) containing registers and internal processor state.
2.  **Translation Front-end**: A translator that converts guest binary instructions into TCG (Tiny Code Generator) opcodes.
3.  **Helper Functions**: C functions called by translated code for complex operations (e.g., floating point, exception handling).
4.  **Accelerator Integration**: Hooks for hardware acceleration like KVM.

#### Target Component Mapping
The following diagram maps high-level architectural components to their specific implementations in the codebase.

**Diagram: Architecture Translation Mapping**
```mermaid
graph TD
    subgraph "Guest Architecture Front-end"
        A["Instruction Decoder"] -- "translate.c" --> B["TCG Opcodes"]
        C["CPU State Struct"] -- "cpu.h" --> D["Env Pointer (TCG)"]
        E["System Registers"] -- "helper.c / cpregs.h" --> F["Access Helpers"]
    end

    subgraph "Target Entities"
        direction LR
        G["ARM: CPUARMState"] 
        H["x86: CPUX86State"]
        I["PPC: CPUPPCState"]
    end

    G -.-> C
    H -.-> C
    I -.-> C
```
**Sources:** [target/arm/cpu.h:200-220](), [target/i386/cpu.h:400-450](), [target/ppc/cpu.h:1000-1100]().

---

### Major CPU Targets

#### ARM / AArch64 Target
The ARM target supports both AArch32 and AArch64 execution states. It utilizes a highly modular system register description table (`ARMCPRegInfo`) to handle the thousands of registers defined by the ARM architecture. It also includes a complex Page Table Walker (PTW) to support various stages of memory translation.

*   **Core State**: `CPUARMState` [target/arm/cpu.h:196-220]().
*   **System Registers**: Managed via `ARMCPRegInfo` structures [target/arm/cpregs.h:1-50]().
*   **Memory Management**: Implemented in the page table walker [target/arm/ptw.c:76-110]().
*   **For details, see [ARM / AArch64 Target](#9.1).**

#### x86 / x86-64 Target
The x86 target emulates the complex CISC instruction set of Intel and AMD processors. It features a sophisticated TCG translator capable of handling legacy 16-bit real mode through 64-bit long mode, including SSE/AVX vector extensions.

*   **Core State**: `CPUX86State` [target/i386/cpu.h:49-140]().
*   **Feature Flags**: Managed through CPUID leaf definitions [target/i386/cpu.c:67-150]().
*   **Acceleration**: Deep integration with KVM for near-native performance [target/i386/kvm/kvm.c:1-100]().
*   **For details, see [x86 / x86-64 Target](#9.2).**

#### PowerPC Target and sPAPR Machine
The PowerPC target supports a broad range of CPUs, from embedded 4xx/e500 cores to server-class POWER8/9/10 processors. It includes specific support for the sPAPR hypervisor interface used in IBM pSeries emulation.

*   **Core State**: `CPUPPCState` [target/ppc/cpu.h:1180-1250]().
*   **Translation**: Uses `translate.c` and architecture-specific macro inclusions [target/ppc/translate.c:83-165]().
*   **Exception Handling**: Detailed in `excp_helper.c` [target/ppc/excp_helper.c:42-110]().
*   **For details, see [PowerPC Target and sPAPR Machine](#9.3).**

#### Other CPU Targets
QEMU supports many other architectures, each providing a unique implementation of the `CPUState` interface:
*   **MIPS**: Legacy and nanoMIPS support.
*   **s390x**: IBM Z-series mainframe emulation with channel subsystem support.
*   **LoongArch**: Modern RISC architecture support.
*   **MicroBlaze**: Xilinx soft-core processor emulation.
*   **For details, see [Other CPU Targets (MIPS, s390x, SPARC, m68k, HPPA, LoongArch, MicroBlaze)](#9.4).**

---

### Hardware Acceleration (KVM)
For targets running on compatible host hardware (e.g., x86 on x86, ARM on ARM), QEMU can use the Kernel-based Virtual Machine (KVM) to execute guest code directly on the host CPU. This bypasses TCG translation for significantly higher performance.

**Diagram: TCG vs KVM Execution Flow**
```mermaid
graph TD
    subgraph "QEMU Process"
        J["Guest Code"] --> K{"Accelerator?"}
        K -- "TCG" --> L["Translator Loop"]
        L --> M["Host Binary"]
        K -- "KVM" --> N["kvm_vcpu_ioctl(KVM_RUN)"]
    end

    subgraph "Host Kernel"
        N --> O["KVM Module"]
        O --> P["Hardware Virtualization (VT-x/SVM/EL2)"]
    end
```
**Sources:** [accel/kvm/kvm-all.c:83-110](), [include/sysemu/kvm.h:1-40]().

### Summary Table: CPU State and Files

| Architecture | State Structure | Primary Translation File | Header File |
| :--- | :--- | :--- | :--- |
| **ARM** | `CPUARMState` | `target/arm/tcg/translate.c` | [target/arm/cpu.h]() |
| **x86** | `CPUX86State` | `target/i386/tcg/translate.c` | [target/i386/cpu.h]() |
| **PowerPC** | `CPUPPCState` | `target/ppc/translate.c` | [target/ppc/cpu.h]() |
| **Xtensa** | `CPUXtensaState` | `target/xtensa/translate.c` | `target/xtensa/cpu.h` |
| **RISC-V** | `CPURISCVState` | `target/riscv/translate.c` | `target/riscv/cpu.h` |

**Sources:** [target/arm/cpu.h:196-200](), [target/i386/cpu.h:49-75](), [target/ppc/cpu.h:1180-1200]().

---

