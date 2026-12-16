<!-- source: DeepWiki mcp.deepwiki.com · repo espressif/qemu · page 2 Espressif SoC Emulation · fetched 2026-11-24 -->

# Espressif SoC Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/xtensa/pic_cpu.c](hw/xtensa/pic_cpu.c)
- [include/exec/breakpoint.h](include/exec/breakpoint.h)
- [target/alpha/translate.c](target/alpha/translate.c)
- [target/mips/tcg/fpu_helper.c](target/mips/tcg/fpu_helper.c)
- [target/mips/tcg/sysemu/lcsr_helper.c](target/mips/tcg/sysemu/lcsr_helper.c)
- [target/riscv/bitmanip_helper.c](target/riscv/bitmanip_helper.c)
- [target/riscv/cpu-qom.h](target/riscv/cpu-qom.h)
- [target/riscv/cpu.c](target/riscv/cpu.c)
- [target/riscv/cpu.h](target/riscv/cpu.h)
- [target/riscv/cpu_bits.h](target/riscv/cpu_bits.h)
- [target/riscv/cpu_cfg.h](target/riscv/cpu_cfg.h)
- [target/riscv/cpu_helper.c](target/riscv/cpu_helper.c)
- [target/riscv/cpu_vendorid.h](target/riscv/cpu_vendorid.h)
- [target/riscv/csr.c](target/riscv/csr.c)
- [target/riscv/debug.c](target/riscv/debug.c)
- [target/riscv/debug.h](target/riscv/debug.h)
- [target/riscv/fpu_helper.c](target/riscv/fpu_helper.c)
- [target/riscv/gdbstub.c](target/riscv/gdbstub.c)
- [target/riscv/helper.h](target/riscv/helper.h)
- [target/riscv/insn32.decode](target/riscv/insn32.decode)
- [target/riscv/insn_trans/trans_privileged.c.inc](target/riscv/insn_trans/trans_privileged.c.inc)
- [target/riscv/insn_trans/trans_rva.c.inc](target/riscv/insn_trans/trans_rva.c.inc)
- [target/riscv/insn_trans/trans_rvb.c.inc](target/riscv/insn_trans/trans_rvb.c.inc)
- [target/riscv/insn_trans/trans_rvbf16.c.inc](target/riscv/insn_trans/trans_rvbf16.c.inc)
- [target/riscv/insn_trans/trans_rvd.c.inc](target/riscv/insn_trans/trans_rvd.c.inc)
- [target/riscv/insn_trans/trans_rvf.c.inc](target/riscv/insn_trans/trans_rvf.c.inc)
- [target/riscv/insn_trans/trans_rvh.c.inc](target/riscv/insn_trans/trans_rvh.c.inc)
- [target/riscv/insn_trans/trans_rvi.c.inc](target/riscv/insn_trans/trans_rvi.c.inc)
- [target/riscv/insn_trans/trans_rvm.c.inc](target/riscv/insn_trans/trans_rvm.c.inc)
- [target/riscv/insn_trans/trans_rvv.c.inc](target/riscv/insn_trans/trans_rvv.c.inc)
- [target/riscv/insn_trans/trans_rvvk.c.inc](target/riscv/insn_trans/trans_rvvk.c.inc)
- [target/riscv/insn_trans/trans_rvzacas.c.inc](target/riscv/insn_trans/trans_rvzacas.c.inc)
- [target/riscv/insn_trans/trans_rvzfh.c.inc](target/riscv/insn_trans/trans_rvzfh.c.inc)
- [target/riscv/insn_trans/trans_svinval.c.inc](target/riscv/insn_trans/trans_svinval.c.inc)
- [target/riscv/insn_trans/trans_xthead.c.inc](target/riscv/insn_trans/trans_xthead.c.inc)
- [target/riscv/internals.h](target/riscv/internals.h)
- [target/riscv/kvm/kvm-cpu.c](target/riscv/kvm/kvm-cpu.c)
- [target/riscv/kvm/kvm_riscv.h](target/riscv/kvm/kvm_riscv.h)
- [target/riscv/kvm/meson.build](target/riscv/kvm/meson.build)
- [target/riscv/machine.c](target/riscv/machine.c)
- [target/riscv/op_helper.c](target/riscv/op_helper.c)
- [target/riscv/pmp.c](target/riscv/pmp.c)
- [target/riscv/pmp.h](target/riscv/pmp.h)
- [target/riscv/pmu.c](target/riscv/pmu.c)
- [target/riscv/pmu.h](target/riscv/pmu.h)
- [target/riscv/tcg/tcg-cpu.c](target/riscv/tcg/tcg-cpu.c)
- [target/riscv/tcg/tcg-cpu.h](target/riscv/tcg/tcg-cpu.h)
- [target/riscv/trace-events](target/riscv/trace-events)
- [target/riscv/translate.c](target/riscv/translate.c)
- [target/riscv/vcrypto_helper.c](target/riscv/vcrypto_helper.c)
- [target/riscv/vector_helper.c](target/riscv/vector_helper.c)
- [target/riscv/vector_internals.c](target/riscv/vector_internals.c)
- [target/riscv/vector_internals.h](target/riscv/vector_internals.h)
- [target/riscv/xthead.decode](target/riscv/xthead.decode)
- [target/sh4/cpu.c](target/sh4/cpu.c)
- [target/sh4/cpu.h](target/sh4/cpu.h)
- [target/sh4/gdbstub.c](target/sh4/gdbstub.c)
- [target/sh4/helper.c](target/sh4/helper.c)
- [target/sh4/helper.h](target/sh4/helper.h)
- [target/sh4/op_helper.c](target/sh4/op_helper.c)
- [target/sh4/translate.c](target/sh4/translate.c)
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
- [tests/tcg/sh4/Makefile.target](tests/tcg/sh4/Makefile.target)
- [tests/tcg/sh4/test-addv.c](tests/tcg/sh4/test-addv.c)
- [tests/tcg/sh4/test-macl.c](tests/tcg/sh4/test-macl.c)
- [tests/tcg/sh4/test-macw.c](tests/tcg/sh4/test-macw.c)
- [tests/tcg/sh4/test-subv.c](tests/tcg/sh4/test-subv.c)

</details>



This page provides a high-level overview of the Espressif Systems SoC (System-on-Chip) families supported in this QEMU fork. The emulation focuses on providing accurate CPU models and peripheral subsystems to support firmware development and testing for the ESP32, ESP32-S3, and ESP32-C3 series.

## Supported SoC Families

The emulation is divided into three primary families based on their CPU architectures and peripheral generations. While they share some common logic, each is implemented as a distinct machine type in QEMU.

| SoC Family | CPU Architecture | Core Count | Primary CPU Type |
|---|---|---|---|
| **ESP32** | Xtensa LX6 | Dual-Core | `TYPE_ESP32_CPU` |
| **ESP32-S3** | Xtensa LX7 | Dual-Core | `TYPE_ESP32S3_CPU` |
| **ESP32-C3** | RISC-V (RV32IMC) | Single-Core | `TYPE_RISCV_CPU_BASE32` |

### ESP32 (Xtensa LX6)
The ESP32 is the legacy dual-core Xtensa machine. It features a complex interrupt controller (`esp32_intc`) and a wide array of peripherals including dual UARTs, SPI, I2C, and hardware crypto accelerators.
For details, see [ESP32 Machine (Xtensa LX6 Dual-Core)](#2.1).

### ESP32-S3 (Xtensa LX7)
The ESP32-S3 upgrades the architecture to Xtensa LX7 and introduces Tensilica Instruction Extensions (TIE) for AI acceleration. The QEMU implementation includes support for these custom instructions via `translate_tie_esp32s3.c`. It also features an updated DMA model (GDMA).
For details, see [ESP32-S3 Machine (Xtensa LX7 Dual-Core)](#2.2).

### ESP32-C3 (RISC-V)
The ESP32-C3 marks the transition to the RISC-V architecture. The QEMU model uses the `EspRISCVCPU` which extends the standard RISC-V core to support Espressif-specific interrupt matrix logic and custom CSRs for cycle counting and debugging.
For details, see [ESP32-C3 Machine (RISC-V Single-Core)](#2.3).

---

## Architectural Overview

The following diagram illustrates how the Espressif-specific CPU types integrate with the standard QEMU CPU hierarchies.

### CPU Entity Relationship
```mermaid
graph TD
    subgraph "Standard QEMU Base"
        [CPUState] --> [ArchCPU]
    end

    subgraph "Xtensa Target Space"
        [ArchCPU] --> [XtensaCPU]
        [XtensaCPU] --> [TYPE_ESP32_CPU]
        [XtensaCPU] --> [TYPE_ESP32S3_CPU]
    end

    subgraph "RISC-V Target Space"
        [ArchCPU] --> [RISCVCPU]
        [RISCVCPU] --> [EspRISCVCPU]
    end

    [CPUXtensaState] --- [XtensaCPU]
    [CPURISCVState] --- [RISCVCPU]
```
**Sources:**
- `target/riscv/cpu.h:197-246` (Definition of `CPURISCVState`)
- `target/riscv/cpu.c:38-44` (RISC-V CPU type definitions)
- `target/xtensa/cpu.h:1-100` (Xtensa CPU state and structure)

---

## Shared Peripheral Model

Espressif SoCs utilize a "Peripheral Matrix" approach where many hardware blocks (UART, SPI, Timers) share similar register layouts across generations, with minor version-specific differences.

### Common Components
*   **UART:** Implemented via `esp32_uart` and its variants.
*   **Interrupts:** Handled via architecture-specific controllers (Xtensa `intc` vs RISC-V `intmatrix`).
*   **Memory Map:** Each SoC defines its own `MemoryRegion` layout, including Internal SRAM, ROM, and Flash mapping via the SPI controller.
*   **GDMA:** A shared DMA engine used in S3 and C3 models to offload data transfers from the CPU.

### Peripheral Bus Mapping
```mermaid
graph LR
    subgraph "CPU Core"
        [CPU_Exec_Loop]
    end

    [CPU_Exec_Loop] -- "AddressSpace" --> [MemoryRegion]

    subgraph "Shared Peripheral Space"
        [MemoryRegion] -- "0x60000000" --> [esp32_uart]
        [MemoryRegion] -- "0x60002000" --> [esp32_spi]
        [MemoryRegion] -- "0x6001F000" --> [esp32_timer]
    end

    [esp32_uart] --- [Chardev_Backend]
    [esp32_spi] --- [m25p80_Flash]
```
**Sources:**
- `target/riscv/cpu_helper.c:38-65` (MMU index and address space handling)
- `target/riscv/translate.c:59-124` (DisasContext and memory index mapping)
- `target/xtensa/translate.c:128-194` (Xtensa global memory and register initialization)

For a deep dive into individual peripheral implementations, see [Shared ESP Peripheral Implementations](#2.4).

---

## CPU Execution and Translation

All Espressif targets utilize QEMU's Tiny Code Generator (TCG).
*   **Xtensa:** Translation is handled in `target/xtensa/translate.c`.
*   **RISC-V:** Translation is handled in `target/riscv/translate.c` using a `decodetree` approach defined in `target/riscv/insn32.decode`.

### Translation Pipeline
1.  **Fetch:** Instructions are fetched from the emulated memory regions.
2.  **Decode:** 
    *   Xtensa uses a manual decoder for LX6/LX7.
    *   RISC-V uses `decode_insn32` [target/riscv/translate.c:214-220]().
3.  **Translate:** Instructions are converted to TCG Ops. For complex operations (like RISC-V Vectors), "Helpers" are invoked.
    *   Example: `gen_helper_vsetvl` [target/riscv/vector_helper.c:34-88]().

**Sources:**
- `target/riscv/translate.c:1-150` (Main RISC-V translation routines)
- `target/riscv/insn32.decode:1-130` (RISC-V instruction patterns)
- `target/xtensa/translate.c:1-100` (Main Xtensa translation routines)

---

