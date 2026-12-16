<!-- source: DeepWiki mcp.deepwiki.com · repo AsahiLinux/m1n1 · page 6 Exception and Interrupt Handling · fetched 2026-11-16 -->

# Exception and Interrupt Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/aic.c](src/aic.c)
- [src/aic.h](src/aic.h)
- [src/aic_regs.h](src/aic_regs.h)
- [src/chickens.c](src/chickens.c)
- [src/cpu_regs.h](src/cpu_regs.h)
- [src/exception.c](src/exception.c)
- [src/exception.h](src/exception.h)
- [src/exception_asm.S](src/exception_asm.S)
- [src/gxf.c](src/gxf.c)
- [src/gxf.h](src/gxf.h)
- [src/gxf_asm.S](src/gxf_asm.S)
- [src/hv_aic.c](src/hv_aic.c)
- [src/hv_asm.S](src/hv_asm.S)
- [src/hv_wdt.c](src/hv_wdt.c)
- [src/wdt.c](src/wdt.c)
- [src/wdt.h](src/wdt.h)
- [tools/gen_reg_include.py](tools/gen_reg_include.py)

</details>



This document describes the exception and interrupt handling mechanisms in m1n1. It covers how CPU exceptions, hardware interrupts, and system errors are captured, processed, and recovered from in the normal m1n1 bootloader context. For information about hypervisor-specific exception handling, see the Hypervisor Core documentation.

## Overview

m1n1's exception handling system provides a framework for managing various types of CPU exceptions and hardware interrupts on Apple Silicon. It includes mechanisms for:

- Setting up exception vectors at different privilege levels (EL0, EL1, EL2, EL3).
- Processing synchronous exceptions, IRQs, FIQs, and system errors (SError).
- Exception recovery through configurable guard mechanisms (`exc_guard`).
- Support for Apple-specific Guarded Execution (GXF) and Guard Levels (GL1/GL2).
- Management of the Apple Interrupt Controller (AIC) and Watchdog (WDT).

```mermaid
flowchart TD
    subgraph "Exception Types"
        SYNC["Synchronous Exception"]
        IRQ["Interrupt Request (IRQ)"]
        FIQ["Fast Interrupt Request (FIQ)"]
        SERR["System Error (SError)"]
    end

    subgraph "Handler Functions (src/exception.c)"
        exc_sync["exc_sync()"]
        exc_irq["exc_irq()"]
        exc_fiq["exc_fiq()"]
        exc_serr["exc_serr()"]
    end

    subgraph "Exception Controls"
        GUARD["exc_guard (enum exc_guard_t)"]
        VBAR["VBAR_ELx Registers"]
        HCR["HCR_EL2 Register"]
    end

    SYNC --> exc_sync
    IRQ --> exc_irq
    FIQ --> exc_fiq
    SERR --> exc_serr

    exc_init["exception_initialize()"] --> VBAR
    exc_init --> HCR
    
    exc_sync --> GUARD
    exc_serr --> GUARD
```

Sources: [src/exception.c:21-23](), [src/exception.c:126-178](), [src/exception.h:15-22]()

## Exception Architecture

The exception handling system utilizes a layered approach with assembly-level entry points that preserve state before calling C-language handlers.

```mermaid
flowchart TD
    subgraph "Exception Vector Table (src/exception_asm.S)"
        VT["_vectors_start"] --> SP0_SYNC["_v_sp0_sync"]
        VT --> SP0_IRQ["_v_sp0_irq"]
        VT --> SP0_FIQ["_v_sp0_fiq"]
        VT --> SP0_SERR["_v_sp0_serr"]
    end

    subgraph "Assembly Logic"
        SP0_SYNC --> EXC_ENTRY["_exc_entry (Save Regs)"]
        SP0_IRQ --> EXC_ENTRY
        SP0_FIQ --> EXC_ENTRY
        SP0_SERR --> EXC_ENTRY
    end

    subgraph "C Handlers (src/exception.c)"
        EXC_ENTRY --> C_SYNC["exc_sync(ctx)"]
        EXC_ENTRY --> C_IRQ["exc_irq(ctx)"]
        EXC_ENTRY --> C_FIQ["exc_fiq(ctx)"]
        EXC_ENTRY --> C_SERR["exc_serr(ctx)"]
    end

    subgraph "Return Path"
        C_SYNC --> EXC_RETURN["_exc_return (Restore Regs)"]
        C_IRQ --> EXC_RETURN
        C_FIQ --> EXC_RETURN
        C_SERR --> EXC_RETURN
        EXC_RETURN --> ERET["eret"]
    end
```

Sources: [src/exception_asm.S:13-97](), [src/exception.h:24-38]()

## Initialization and Setup

The system is initialized via `exception_initialize()`, which configures the Vector Base Address Register (`VBAR_ELx`) based on the current exception level [src/exception.c:126-132]().

### Key Initialization Steps:
1. **Vector Setup**: Sets `VBAR_EL3` or `VBAR_EL1` to point to `_vectors_start` [src/exception.c:128-131]().
2. **FIQ Suppression**: Clears timer control registers (`CNTP_CTL_EL0`, `CNTV_CTL_EL0`) and IPI pending bits [src/exception.c:134-143](). On chips with `fast_ipi` support, it also clears `SYS_IMP_APL_PMCR0` and the IPI status register `SYS_IMP_APL_IPI_SR_EL1` [src/exception.c:140-143]().
3. **Interrupt Masking**: Enables SError, IRQ, and FIQ on the boot CPU by clearing `DAIF` bits [src/exception.c:157-158](). Secondary CPUs have IRQ/FIQ disabled initially [src/exception.c:160]().
4. **Hypervisor Config**: If in EL2, it sets up `HCR_EL2` with API/APK (Pointer Authentication), `E2H` (Enhanced EL2), `TGE` (Trap General Exceptions), and forwarding for IRQ/FIQ/SError (`AMO`, `IMO`, `FMO`) [src/exception.c:162-177]().

Sources: [src/exception.c:126-178](), [src/chickens.c:66-76]()

## Exception Levels and Transitions

m1n1 can transition between exception levels for specific tasks using "call" thunks defined in assembly.

- **`el0_call`**: Transitions to EL0 to execute a function using `el0_stack`. It captures PSTATE, sets `SPSR_EL1`, and configures `ELR_EL1` to a thunk before executing `eret` [src/exception_asm.S:99-138]().
- **`el1_call`**: Transitions to EL1. If currently in EL2, it may temporarily disable `HCR_EL2.TGE` to allow EL1 execution and sets `SPSR_EL1` to EL1h mode [src/exception_asm.S:158-198]().
- **`el3_call`**: Triggers an `smc 42` to enter EL3 [src/exception_asm.S:260-264]().

### Guarded Execution (GXF)
On supported Apple Silicon chips (starting with M1), m1n1 handles **Guarded Levels (GL1/GL2)**. This is a proprietary extension where the CPU runs in a "guarded" state with restricted permissions, often used in conjunction with SPRR (Permission Restriction Registers).

- **`gxf_init`**: Allocates 16KB stacks for GL1/GL2 for each CPU and initializes the GXF context [src/gxf.c:19-29]().
- **`gl1_call` / `gl2_call`**: Wrappers that enable GXF and SPRR configurations before calling `gxf_enter` [src/gxf.c:72-117]().
- **`gxf_enter`**: Uses the `genter` instruction to enter guarded mode [src/gxf_asm.S:34-36]().
- **`in_gl12`**: Checks `SYS_IMP_APL_GXF_STATUS_EL1` bit `GXF_STATUS_GUARDED` to determine if the CPU is currently in a guarded state [src/gxf.c:42-48]().

Sources: [src/gxf.c:1-117](), [src/gxf_asm.S:1-94](), [src/exception.c:105-124](), [src/cpu_regs.h:12-20]()

## Interrupt and Error Handling

### Apple Interrupt Controller (AIC)
The AIC manages hardware interrupts and Inter-Processor Interrupts (IPI). m1n1 supports AIC versions 1, 2, and 3, handling the architectural differences via a `struct aic` abstraction [src/aic.c:12-45]().

- **`aic_init`**: Locates the AIC node in the Apple Device Tree (ADT) at `/arm-io/aic`, identifies the version (compatible strings `aic,1`, `aic,2`, or `aic,3`), and maps the base register address [src/aic.c:149-190]().
- **`aic_ack`**: Reads the `event` register (e.g., `AIC_EVENT` 0x2004) to identify the pending interrupt. The value encodes the Die ID, Event Type (HW or IPI), and the IRQ Number [src/aic.c:209-212](), [src/aic_regs.h:46-48]().
- **`aic_set_sw`**: Manually triggers software interrupts by writing to `sw_set` or `sw_clr` registers [src/aic.c:192-202]().
- **Hypervisor Integration**: The hypervisor can trace AIC events by hooking the `event` register access using `hv_map_hook` [src/hv_aic.c:89-92]().

### Watchdog (WDT)
m1n1 manages the Apple Watchdog to prevent unexpected resets during boot or to force a reboot.

- **`wdt_disable`**: Locates `/arm-io/wdt` in the ADT. It disables the primary watchdog by writing 0 to `WDT_CTL`. If the `wdt-version` is 2 or 3, it also disables the secondary watchdog [src/wdt.c:14-49]().
- **`wdt_reboot`**: Forces a system reset by setting `WDT_ALARM` to a non-zero value, resetting `WDT_COUNT` to 0, and writing 4 to `WDT_CTL` [src/wdt.c:51-59]().

Sources: [src/aic.c:1-213](), [src/aic_regs.h:1-59](), [src/wdt.c:1-60](), [src/hv_aic.c:27-55]()

## Recovery and Diagnostics

### Exception Guard Mechanism
The `exc_guard` variable (of type `enum exc_guard_t`) allows m1n1 to survive exceptions during sensitive operations (like probing memory or registers).

- **`GUARD_SKIP`**: Increments the Exception Link Register (`ELR`) by 4 to skip the faulting instruction [src/exception.c:323-326]().
- **`GUARD_MARK`**: Sets the target register `x0` to the sentinel value `0xdeadbeefdeadbeef` and skips the instruction [src/exception.c:327-333]().
- **`GUARD_RETURN`**: Forces an immediate return from the function where the exception occurred by setting `ELR` to the value in `x30` (link register) [src/exception.c:334-338]().

### Diagnostics
When an unhandled exception occurs, `print_regs()` provides a detailed dump for debugging:

- **Registers**: Full dump of `x0` through `x30` [src/exception.c:200-207]().
- **System State**: MPIDR (CPU ID), PC (ELR), SP, and SPSR (Saved Program Status Register) [src/exception.c:196-218]().
- **Syndrome**: ESR (Exception Syndrome Register) decoded using the `ec_table` which maps hex codes to human-readable strings like "data abort", "instruction abort", or "SError" [src/exception.c:45-87](), [src/exception.c:224-225]().
- **Faults**: FAR (Fault Address Register) indicating the address that triggered a memory fault [src/exception.c:222]().
- **Apple-specific status**: L2 Cache error status (`SYS_IMP_APL_L2C_ERR_STS`), address, and info registers are printed to help diagnose hardware-level memory errors [src/exception.c:227-230]().

Sources: [src/exception.c:185-233](), [src/exception.h:15-22](), [src/exception.c:317-345]()

---

