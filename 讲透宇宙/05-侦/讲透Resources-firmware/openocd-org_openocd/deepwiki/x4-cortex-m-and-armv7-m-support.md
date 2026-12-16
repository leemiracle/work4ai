<!-- source: DeepWiki mcp.deepwiki.com · repo openocd-org/openocd · extra page Cortex-M and ARMv7-M Support · fetched 2026-11-16 -->

# Cortex-M and ARMv7-M Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jtag/drivers/nulink_usb.c](src/jtag/drivers/nulink_usb.c)
- [src/jtag/drivers/stlink_usb.c](src/jtag/drivers/stlink_usb.c)
- [src/jtag/drivers/ti_icdi_usb.c](src/jtag/drivers/ti_icdi_usb.c)
- [src/jtag/hla/hla_interface.c](src/jtag/hla/hla_interface.c)
- [src/jtag/hla/hla_interface.h](src/jtag/hla/hla_interface.h)
- [src/jtag/hla/hla_layout.c](src/jtag/hla/hla_layout.c)
- [src/jtag/hla/hla_layout.h](src/jtag/hla/hla_layout.h)
- [src/target/arm.h](src/target/arm.h)
- [src/target/armv4_5.c](src/target/armv4_5.c)
- [src/target/armv4_5.h](src/target/armv4_5.h)
- [src/target/armv7m.c](src/target/armv7m.c)
- [src/target/armv7m.h](src/target/armv7m.h)
- [src/target/armv7m_trace.c](src/target/armv7m_trace.c)
- [src/target/armv7m_trace.h](src/target/armv7m_trace.h)
- [src/target/cortex_m.c](src/target/cortex_m.c)
- [src/target/cortex_m.h](src/target/cortex_m.h)
- [src/target/hla_target.c](src/target/hla_target.c)
- [tcl/interface/nulink.cfg](tcl/interface/nulink.cfg)
- [tcl/interface/stlink-dap.cfg](tcl/interface/stlink-dap.cfg)
- [tcl/interface/stlink-hla.cfg](tcl/interface/stlink-hla.cfg)
- [tcl/interface/stlink.cfg](tcl/interface/stlink.cfg)
- [tcl/interface/ti-icdi.cfg](tcl/interface/ti-icdi.cfg)

</details>



## Purpose and Scope

This page describes OpenOCD's support for ARM Cortex-M microcontroller cores, including the ARMv6-M, ARMv7-M, and ARMv8-M architecture variants. It covers the debug infrastructure, register access mechanisms, breakpoint/watchpoint implementation, and the distinction between direct DAP access and High-Level Adapter (HLA) implementations.

For information about other ARM architectures, see [Cortex-A and ARMv7-A Support]() and [ARM7, ARM9, ARM11, and XScale Support](). For the generic target management framework, see [Target Management Framework](). For the ARM Debug Interface that Cortex-M uses, see [ARM Debug Interface Architecture (ADI v5/v6)]().

## Architecture Overview

OpenOCD supports Cortex-M cores across three ARM architecture profiles:

| Architecture | Cores | Features |
|--------------|-------|----------|
| ARMv6-M | Cortex-M0, M0+, M1 | Basic debug, no DWT tracing, no FPB remapping |
| ARMv7-M | Cortex-M3, M4, M7 | Full FPB, DWT profiling, optional FPU |
| ARMv8-M | Cortex-M23, M33, M35P, M52, M55, M85 | TrustZone security extension, additional stack limit registers |

The core detection and configuration is defined in [src/target/cortex_m.c:53-144](), where each `cortex_m_part_info` entry specifies the implementation part number, name, architecture version, and feature flags such as FPU presence.

**Supported Cortex-M Variants**

```mermaid
graph TB
    subgraph ARMv6-M["ARMv6-M Architecture"]
        M0["Cortex-M0<br/>PARTNO: 0xC20"]
        M0P["Cortex-M0+<br/>PARTNO: 0xC60"]
        M1["Cortex-M1<br/>PARTNO: 0xC21"]
    end
    
    subgraph ARMv7-M["ARMv7-M Architecture"]
        M3["Cortex-M3<br/>PARTNO: 0xC23<br/>TAR_AUTOINCR_BLOCK_4K"]
        M4["Cortex-M4<br/>PARTNO: 0xC24<br/>FPv4, TAR_AUTOINCR_BLOCK_4K"]
        M7["Cortex-M7<br/>PARTNO: 0xC27<br/>FPv5"]
    end
    
    subgraph ARMv8-M["ARMv8-M Architecture + TrustZone"]
        M23["Cortex-M23<br/>PARTNO: 0xD20"]
        M33["Cortex-M33<br/>PARTNO: 0xD21<br/>FPv5"]
        M35P["Cortex-M35P<br/>PARTNO: 0xD31<br/>FPv5"]
        M52["Cortex-M52<br/>PARTNO: 0xD24<br/>FPv5"]
        M55["Cortex-M55<br/>PARTNO: 0xD22<br/>FPv5"]
        M85["Cortex-M85<br/>PARTNO: 0xD23<br/>FPv5"]
        STAR_MC1["STAR-MC1<br/>PARTNO: 0x132<br/>FPv5"]
        INFINEON_SLX2["Infineon-SLx2<br/>PARTNO: 0xDB0"]
        REALTEK_M200["Real-M200 (KM0)<br/>PARTNO: 0xd20"]
        REALTEK_M300["Real-M300 (KM4)<br/>PARTNO: 0xd22<br/>FPv5"]
    end
```

Sources: [src/target/cortex_m.c:53-144](), [src/target/cortex_m.h:52-71]()

## Type Hierarchy

Cortex-M support is built on a three-layer type hierarchy that separates generic ARM functionality from ARMv7-M specifics and Cortex-M implementation details.

**Cortex-M Type Hierarchy**

```mermaid
graph TB
    target["struct target<br/>target.h<br/>Generic target interface"]
    
    arm["struct arm<br/>arm.h<br/>- common_magic: ARM_COMMON_MAGIC<br/>- core_cache: Register cache<br/>- pc, cpsr: Core registers<br/>- core_mode: ARM_MODE_THREAD/HANDLER<br/>- core_state: ARM_STATE_THUMB<br/>- arch: ARM_ARCH_V6M/V7M/V8M"]
    
    armv7m["struct armv7m_common<br/>armv7m.h<br/>- common_magic: ARMV7M_COMMON_MAGIC<br/>- exception_number: Current exception<br/>- debug_ap: Access Port pointer<br/>- fp_feature: FPU type<br/>- demcr: Exception/Monitor control<br/>- is_hla_target: bool<br/>- load_core_reg_u32()<br/>- store_core_reg_u32()"]
    
    cortex_m["struct cortex_m_common<br/>cortex_m.h<br/>- common_magic: CORTEX_M_COMMON_MAGIC<br/>- dcb_dhcsr: DHCSR cache<br/>- dcb_dhcsr_cumulated_sticky<br/>- nvic_dfsr: Debug fault status<br/>- fp_num_code: FPB comparators<br/>- fp_comparator_list<br/>- dwt_num_comp: DWT comparators<br/>- dwt_comparator_list<br/>- soft_reset_config<br/>- isrmasking_mode<br/>- slow_register_read"]
    
    hla["hla_target<br/>hla_target.c<br/>Uses cortex_m_common<br/>but is_hla_target=true<br/>Simplified register access"]
    
    target --> arm
    arm --> armv7m
    armv7m --> cortex_m
    armv7m -.HLA variant.-> hla
    
    style arm fill:#f9f9f9
    style armv7m fill:#f0f0f0
    style cortex_m fill:#e8e8e8
    style hla fill:#e0e0e0
```

Sources: [src/target/cortex_m.h:271-315](), [src/target/armv7m.h:231-259](), [src/target/arm.h:176-259](), [src/target/hla_target.c:157-178]()

The type conversion functions enable safe navigation of this hierarchy:

- `target_to_arm()` - Convert target to generic ARM (unchecked) [src/target/arm.h:262-265]()
- `target_to_armv7m()` / `target_to_armv7m_safe()` - Convert to ARMv7-M layer [src/target/armv7m.h:272-303]()
- `target_to_cm()` / `target_to_cortex_m_safe()` - Convert to Cortex-M layer [src/target/cortex_m.h:345-371]()

Sources: [src/target/arm.h:262-272](), [src/target/armv7m.h:272-303](), [src/target/cortex_m.h:345-371]()

## Debug Control Block (DCB)

The Debug Control Block provides the primary interface for controlling and monitoring Cortex-M debug state. All DCB registers are memory-mapped in the System Control Space (SCS) at fixed addresses.

**DCB Register Map**

| Register | Address | Purpose |
|----------|---------|---------|
| DHCSR | 0xE000EDF0 | Debug Halting Control and Status Register |
| DCRSR | 0xE000EDF4 | Debug Core Register Selector Register |
| DCRDR | 0xE000EDF8 | Debug Core Register Data Register |
| DEMCR | 0xE000EDFC | Debug Exception and Monitor Control Register |
| DSCSR | 0xE000EE08 | Debug Security Control and Status Register (ARMv8-M) |

Sources: [src/target/cortex_m.h:86-91]()

### DHCSR - Debug Halting Control and Status

The DHCSR register controls debug mode entry/exit and reports the core's current execution state. All writes to DHCSR must include the debug key `0xA05F` in bits [31:16] or the write is ignored.

**DHCSR Bit Fields**

```mermaid
graph LR
    subgraph "Control Bits (Write)"
        DBGKEY["DBGKEY[31:16]<br/>Must be 0xA05F"]
        C_DEBUGEN["C_DEBUGEN[0]<br/>Enable debug"]
        C_HALT["C_HALT[1]<br/>Halt request"]
        C_STEP["C_STEP[2]<br/>Single step"]
        C_MASKINTS["C_MASKINTS[3]<br/>Mask interrupts"]
    end
    
    subgraph "Status Bits (Read)"
        S_REGRDY["S_REGRDY[16]<br/>Register ready"]
        S_HALT["S_HALT[17]<br/>Core halted"]
        S_SLEEP["S_SLEEP[18]<br/>Core sleeping"]
        S_LOCKUP["S_LOCKUP[19]<br/>Core locked up"]
        S_RETIRE_ST["S_RETIRE_ST[24]<br/>Instruction retired<br/>(sticky)"]
        S_RESET_ST["S_RESET_ST[25]<br/>Reset detected<br/>(sticky)"]
    end
```

Sources: [src/target/cortex_m.h:175-186]()

OpenOCD maintains a cached copy of DHCSR in `cortex_m->dcb_dhcsr` and accumulates sticky bits separately in `cortex_m->dcb_dhcsr_cumulated_sticky`. The sticky bits `S_RETIRE_ST` and `S_RESET_ST` are cleared on read, so OpenOCD preserves them to detect reset events even if multiple reads occur between polls.

The function `cortex_m_read_dhcsr_atomic_sticky()` at [src/target/cortex_m.c:163-176]() performs this atomic read and sticky bit accumulation. The cumulated sticky reset bit is used to detect external resets in `cortex_m_poll_one()` at [src/target/cortex_m.c:1002-1025]().

Sources: [src/target/cortex_m.c:154-176](), [src/target/cortex_m.c:1002-1025]()

### DCRSR/DCRDR - Register Access Mechanism

Cortex-M cores access CPU registers through an indirect mechanism using DCRSR (selector) and DCRDR (data) registers. This design allows access to all core registers, including those in different banking contexts, through the memory-mapped debug interface.

**Register Access Protocol**

```mermaid
sequenceDiagram
    participant OpenOCD
    participant DCRSR as "DCRSR<br/>0xE000EDF4"
    participant DCRDR as "DCRDR<br/>0xE000EDF8"
    participant DHCSR as "DHCSR<br/>0xE000EDF0"
    participant Core as "CPU Core"
    
    Note over OpenOCD,Core: Read Register
    OpenOCD->>DCRSR: Write regsel (e.g., 0 for R0)
    DCRSR->>Core: Request register value
    Core->>DCRDR: Write register value
    Core->>DHCSR: Set S_REGRDY bit
    OpenOCD->>DHCSR: Poll S_REGRDY
    OpenOCD->>DCRDR: Read register value
    
    Note over OpenOCD,Core: Write Register
    OpenOCD->>DCRDR: Write new value
    OpenOCD->>DCRSR: Write regsel | DCRSR_WNR
    DCRSR->>Core: Write register value
    Core->>DHCSR: Set S_REGRDY bit
    OpenOCD->>DHCSR: Poll S_REGRDY
```

Sources: [src/target/cortex_m.c:178-231](), [src/target/cortex_m.c:400-448]()

**DCRSR Register Selectors**

The DCRSR `regsel` field maps to specific core registers:

| Selector Range | Registers |
|----------------|-----------|
| 0-12 | R0-R12 (general purpose) |
| 13 | SP (R13, stack pointer - MSP or PSP) |
| 14 | LR (R14, link register) |
| 15 | PC (program counter) |
| 16 | xPSR (combined PSR) |
| 17 | MSP (Main Stack Pointer) |
| 18 | PSP (Process Stack Pointer) |
| 20 | CONTROL/FAULTMASK/BASEPRI/PRIMASK (packed) |
| 0x21 | FPSCR (floating-point status) |
| 0x40-0x5F | S0-S31 (FPU single-precision registers) |

Sources: [src/target/armv7m.h:28-104](), [src/target/armv7m.c:274-319]()

OpenOCD provides two register access strategies:

1. **Fast register read** (`cortex_m_fast_read_all_regs()`) - Queues all register reads in a batch, then executes the queue. This avoids polling `S_REGRDY` for each register, achieving significant performance improvement. Implemented in [src/target/cortex_m.c:275-398]().

2. **Slow register read** (`cortex_m_slow_read_all_regs()`) - Polls `S_REGRDY` after each register access. Used when the target is slow to respond or when fast read fails. Implemented in [src/target/cortex_m.c:233-256]().

The system automatically switches to slow mode if `S_REGRDY` is not set when expected, setting `cortex_m->slow_register_read = true`.

Sources: [src/target/cortex_m.c:233-398](), [src/target/cortex_m.h:304]()

### DEMCR - Debug Exception and Monitor Control

The DEMCR register enables various debug features including vector catch, trace, and debug monitor exceptions.

**DEMCR Bit Assignments**

| Bit | Name | Purpose |
|-----|------|---------|
| 24 | TRCENA | Global enable for DWT, ITM, ETM, TPIU |
| 10 | VC_HARDERR | Vector catch on HardFault |
| 9 | VC_INTERR | Vector catch on interrupt error |
| 8 | VC_BUSERR | Vector catch on BusFault |
| 7 | VC_STATERR | Vector catch on state error |
| 6 | VC_CHKERR | Vector catch on check error |
| 5 | VC_NOCPERR | Vector catch on coprocessor error |
| 4 | VC_MMERR | Vector catch on MemManage fault |
| 0 | VC_CORERESET | Vector catch on core reset |

Sources: [src/target/cortex_m.h:188-198]()

OpenOCD preserves user-configured DEMCR settings (stored in `armv7m->demcr`) and adds `TRCENA` bit automatically when writing. This allows the user to configure vector catch settings via commands while ensuring trace components remain enabled.

The DEMCR value is restored during reset recovery in `cortex_m_endreset_event()` at [src/target/cortex_m.c:649]().

Sources: [src/target/cortex_m.c:618-651](), [src/target/cortex_m.h:188-198]()

## Flash Patch and Breakpoint (FPB) Unit

The FPB provides hardware breakpoint capability by comparing the program counter against configured comparators. When a match occurs, the core either halts (if `C_DEBUGEN` is set) or executes a breakpoint instruction.

**FPB Architecture**

```mermaid
graph TB
    subgraph FPB_Unit["Flash Patch and Breakpoint Unit"]
        FP_CTRL["FP_CTRL<br/>0xE0002000<br/>- Enable: bit[0]<br/>- Key: bit[1]<br/>- NUM_CODE: bits[7:4]<br/>- NUM_LIT: bits[11:8]<br/>- REV: bits[31:28]"]
        
        FP_REMAP["FP_REMAP<br/>0xE0002004<br/>Remap address"]
        
        FP_COMP0["FP_COMP0<br/>0xE0002008"]
        FP_COMP1["FP_COMP1<br/>0xE000200C"]
        FP_COMPN["FP_COMP2-N<br/>0xE0002010+"]
    end
    
    PC["Program Counter"] -->|Compare| FP_COMP0
    PC -->|Compare| FP_COMP1
    PC -->|Compare| FP_COMPN
    
    FP_COMP0 -->|Match| HALT["Halt or<br/>Breakpoint"]
    FP_COMP1 -->|Match| HALT
    FP_COMPN -->|Match| HALT
```

Sources: [src/target/cortex_m.h:108-118](), [src/target/cortex_m.c:589-605]()

**FP_COMP Register Format**

Each comparator register contains:
- Bits [31:2]: Breakpoint address (aligned)
- Bits [1:0]: REPLACE mode
  - `00` (FPCR_REPLACE_REMAP): Remap (not used for breakpoints)
  - `01` (FPCR_REPLACE_BKPT_LOW): Match on lower halfword
  - `10` (FPCR_REPLACE_BKPT_HIGH): Match on upper halfword
  - `11` (FPCR_REPLACE_BKPT_BOTH): Match on both halfwords

Sources: [src/target/cortex_m.h:238-244]()

OpenOCD manages FPB comparators through `struct cortex_m_fp_comparator`:

```c
struct cortex_m_fp_comparator {
    bool used;              // Comparator is allocated
    int type;               // FPCR_CODE or FPCR_LITERAL
    uint32_t fpcr_value;    // Value written to FP_COMPx
    uint32_t fpcr_address;  // Address of FP_COMPx register
};
```

The FPB is probed during target examination in `cortex_m_examine()`, which reads `FP_CTRL` to determine the number of code and literal comparators available. The array `cortex_m->fp_comparator_list` is allocated with entries for all comparators.

Sources: [src/target/cortex_m.h:245-250](), [src/target/cortex_m.c:2222-2303]()

### Breakpoint Implementation

When a breakpoint is added via `cortex_m_add_breakpoint()` at [src/target/cortex_m.c:1685-1761]():

1. Check if an unused FPB comparator is available
2. Calculate the appropriate `REPLACE` mode based on address alignment and instruction size
3. Write the comparator value to the FP_COMPx register
4. Mark the comparator as used

When execution halts, OpenOCD checks the NVIC Debug Fault Status Register (DFSR) to determine the halt reason. The DFSR BKPT bit indicates a breakpoint was hit.

Sources: [src/target/cortex_m.c:1685-1761](), [src/target/cortex_m.c:707-731]()

### FPB State Preservation

The FPB and its comparators are not preserved across resets on some early silicon. OpenOCD maintains the expected state in `fp_comparator_list` and restores all comparators in `cortex_m_endreset_event()` at [src/target/cortex_m.c:664-671]():

```c
/* Restore FPB registers */
for (unsigned int i = 0; i < cortex_m->fp_num_code + cortex_m->fp_num_lit; i++) {
    retval = target_write_u32(target, fp_list[i].fpcr_address, fp_list[i].fpcr_value);
    if (retval != ERROR_OK)
        return retval;
}
```

Sources: [src/target/cortex_m.c:657-671]()

## Data Watchpoint and Trace (DWT) Unit

The DWT provides data watchpoints (read/write breakpoints) and optional performance monitoring features including cycle counting and PC sampling. While the FPB compares the program counter, the DWT compares data addresses during load/store operations.

**DWT Register Map**

| Register | Address | Purpose |
|----------|---------|---------|
| DWT_CTRL | 0xE0001000 | Control register, reports comparator count |
| DWT_CYCCNT | 0xE0001004 | Cycle count register (if present) |
| DWT_PCSR | 0xE000101C | Program Counter Sample Register |
| DWT_COMP0 | 0xE0001020 | Comparator 0 address |
| DWT_MASK0 | 0xE0001024 | Comparator 0 mask |
| DWT_FUNCTION0 | 0xE0001028 | Comparator 0 function |
| DWT_DEVARCH | 0xE0001FBC | Device Architecture Register |

Sources: [src/target/cortex_m.h:96-104]()

**DWT Comparator Structure**

```mermaid
graph LR
    subgraph Comparator["DWT Comparator"]
        COMP["COMP<br/>Address to match"]
        MASK["MASK<br/>Bits to ignore<br/>(0-31)"]
        FUNCTION["FUNCTION<br/>- Match type<br/>- Size<br/>- Enable"]
    end
    
    DataAddr["Data Address"] --> COMP
    MASK --> COMP
    FUNCTION -->|Match| FUNCTION
    FUNCTION -->|Trigger| Event["Debug Event<br/>or Trace"]
```

The FUNCTION register configures each comparator:
- **FUNCTION bits [3:0]**: Match type
  - `0x4`: Instruction fetch (PC watchpoint)
  - `0x5`: Data read 
  - `0x6`: Data write
  - `0x7`: Data read or write
- **FUNCTION bits [11:10]**: Data size
  - `0`: Byte
  - `1`: Halfword
  - `2`: Word

Sources: [src/target/cortex_m.h:252-258]()

### Watchpoint Implementation

OpenOCD represents DWT comparators with `struct cortex_m_dwt_comparator`:

```c
struct cortex_m_dwt_comparator {
    bool used;
    uint32_t comp;                     // Address value
    uint32_t mask;                     // Mask value
    uint32_t function;                 // Function configuration
    uint32_t dwt_comparator_address;   // Base address of this comparator
};
```

When a watchpoint is added via `cortex_m_add_watchpoint()`:

1. Allocate an unused DWT comparator
2. Calculate the MASK value based on the watchpoint length
3. Configure FUNCTION based on the watchpoint type (read/write/access)
4. Write COMP, MASK, and FUNCTION registers

The DWT comparators are restored after reset in the same manner as FPB comparators in `cortex_m_endreset_event()` at [src/target/cortex_m.c:673-687]().

Sources: [src/target/cortex_m.c:1925-2016](), [src/target/cortex_m.c:673-687]()

## ITM/ETM Trace Support

Cortex-M cores support Instruction Trace Macrocell (ITM) and Embedded Trace Macrocell (ETM) for real-time instruction and data tracing.

### ITM (Instruction Trace Macrocell)

The ITM provides a simple mechanism for application-driven trace messages. Software writes to ITM stimulus registers, and these messages are then output via the TPIU (Trace Port Interface Unit) to the debug probe.

**ITM Registers**

| Register | Address | Purpose |
|----------|---------|---------|
| ITM_BASE | 0xE0000000 | Base address for ITM registers |
| ITM_TER0 | 0xE0000E00 | Trace Enable Register 0 |
| ITM_TPR | 0xE0000E40 | Trace Privilege Register |
| ITM_TCR | 0xE0000E80 | Trace Control Register |
| ITM_LAR | 0xE0000FB0 | Lock Access Register |

Sources: [src/target/cortex_m.h:26-33]()

OpenOCD enables ITM tracing by:
1. Unlocking ITM registers by writing to `ITM_LAR`.
2. Setting `ITMENA` bit in `ITM_TCR` to enable ITM.
3. Setting `ITM_TER0` to enable stimulus ports.

The `cortex_m_itm_enable()` function at [src/target/cortex_m.c:2500-2526]() handles this configuration.

Sources: [src/target/cortex_m.c:2500-2526]()

### ETM (Embedded Trace Macrocell)

ETM provides more sophisticated hardware-based instruction and data tracing. It captures program flow, data accesses, and other events without requiring software intervention. ETM trace data is compressed and streamed out through the TPIU.

OpenOCD's ETM support is primarily implemented in `src/target/etm.c` and `src/target/etm.h`. It supports ETMv1.3 architecture and newer versions through ADIv5.

**ETM Register Access**

Older ETM versions (up to ETMv1.3) are accessed via a dedicated JTAG scan chain. Newer versions (CoreSight ETM9, ETMv3.2+) are accessed through the ADIv5 Debug Access Port (DAP) via memory-mapped registers or coprocessor instructions.

The `etm_get_reg()` and `etm_set_reg_w_exec()` functions in [src/target/etm.c:208-211]() and [src/target/etm.c:270-282]() provide the register access mechanisms for ETM.

Sources: [src/target/etm.c:19-39](), [src/target/etm.c:208-211](), [src/target/etm.c:270-282]()

### ETB (Embedded Trace Buffer)

The ETB is an optional on-chip SRAM buffer that stores trace data from the ETM or ITM when a dedicated trace port is not available or desired. OpenOCD can read the contents of the ETB.

**ETB Register Access**

ETB registers are typically accessed via a dedicated JTAG scan chain. The `etb_get_reg()` and `etb_set_reg_w_exec()` functions in [src/target/etb.c:89-110]() and [src/target/etb.c:270-282]() handle ETB register access.

Sources: [src/target/etb.c:29](), [src/target/etb.c:89-110](), [src/target/etb.c:270-282]()

## Target Polling and State Management

OpenOCD continuously polls the target to detect state changes (halt, resume, reset) and handle debug events. The polling mechanism is central to responsive debugging.

**Cortex-M Polling Flow**

```mermaid
graph TD
    Poll["cortex_m_poll()"] --> SMP{SMP target?}
    
    SMP -->|Yes| PollSMP["cortex_m_poll_smp()<br/>Poll all cores<br/>Coordinate halts"]
    SMP -->|No| PollOne["cortex_m_poll_one()"]
    
    PollOne --> ReadDHCSR["cortex_m_read_dhcsr_atomic_sticky()<br/>Read DHCSR, accumulate sticky bits"]
    
    ReadDHCSR --> CheckLockup{S_LOCKUP?}
    CheckLockup -->|Yes| ClearLockup["Clear lockup:<br/>Write C_HALT to DHCSR<br/>Set debug_reason = DBGRQ"]
    
    CheckLockup -->|No| CheckReset{S_RESET_ST<br/>in cumulated?}
    
    CheckReset -->|Yes| HandleReset["state = TARGET_RESET<br/>Clear cumulated bit<br/>Call cortex_m_endreset_event()"]
    
    CheckReset -->|No| CheckHalt{S_HALT?}
    
    CheckHalt -->|Yes| HandleHalt["state = TARGET_HALTED<br/>Call cortex_m_debug_entry()<br/>Fire TARGET_EVENT_HALTED"]
    
    CheckHalt -->|No| CheckRetire{S_RETIRE_ST<br/>or S_SLEEP?}
    
    CheckRetire -->|Yes| Running["state = TARGET_RUNNING"]
    CheckRetire -->|No| Unknown["state = TARGET_UNKNOWN"]
    
    HandleReset --> Continue["Continue to<br/>next poll"]
    HandleHalt --> Continue
    Running --> Continue
    Unknown --> Continue
```

Sources: [src/target/cortex_m.c:968-1123](), [src/target/cortex_m.c:1198-1232]()

### Sticky Bit Accumulation

The `S_RESET_ST` and `S_RETIRE_ST` bits in DHCSR are cleared on read, creating a race condition where a reset occurring between polls might be missed. OpenOCD solves this by accumulating these sticky bits in `cortex_m->dcb_dhcsr_cumulated_sticky`.

The accumulation logic in `cortex_m_cumulate_dhcsr_sticky()` at [src/target/cortex_m.c:155-159]():

```c
static inline void cortex_m_cumulate_dhcsr_sticky(struct cortex_m_common *cortex_m,
        uint32_t dhcsr)
{
    cortex_m->dcb_dhcsr_cumulated_sticky |= dhcsr;
}
```

This ensures that even if multiple DHCSR reads occur before processing, the reset event is detected.

Sources: [src/target/cortex_m.c:154-176](), [src/target/cortex_m.c:1002-1025]()

### Debug Entry

When the target halts, `cortex_m_debug_entry()` at [src/target/cortex_m.c:845-966]() performs several critical tasks:

1. **Interrupt masking**: Immediately set `C_MASKINTS` to prevent interrupts from piling up during debug
2. **Clear halt condition**: Write `C_HALT` to DHCSR to acknowledge the halt
3. **Read all registers**: Use fast or slow register read to populate the register cache
4. **Determine execution mode**: Parse xPSR to determine if in Handler mode or Thread mode, and whether using MSP or PSP
5. **Examine debug reason**: Check NVIC_DFSR to determine why the halt occurred (breakpoint, watchpoint, etc.)
6. **Handle Cortex-M7 erratum**: Check for erratum 3092511 where breakpoint and exception can cause incorrect halt address

Sources: [src/target/cortex_m.c:845-966]()

### Reset Handling

When a reset is detected (via `S_RESET_ST`), `cortex_m_endreset_event()` at [src/target/cortex_m.c:607-705]() restores the debug environment:

1. **Enable debug**: Write `C_DEBUGEN` to DHCSR
2. **Configure interrupt masking**: Apply the configured masking mode
3. **Restore DEMCR**: Write user vector catch settings plus `TRCENA`
4. **Enable FPB**: Re-enable the Flash Patch and Breakpoint unit
5. **Restore FPB comparators**: Rewrite all breakpoint configurations
6. **Restore DWT comparators**: Rewrite all watchpoint configurations
7. **Invalidate register cache**: Mark all cached register values as stale

Sources: [src/target/cortex_m.c:607-705]()

## Register Cache Architecture

OpenOCD maintains a cached copy of all core registers to minimize target accesses. The register cache is organized hierarchically with the ARMv7-M layer defining the register set and the Cortex-M layer providing the access mechanism.

**Register Cache Structure**

```mermaid
graph TB
    RegCache["struct reg_cache<br/>armv7m->arm.core_cache"]
    
    RegList["struct reg reg_list[]<br/>Array of all registers"]
    
    RegCache --> RegList
    
    subgraph CoreRegs["Core Registers (0-16)"]
        R0["r0-r12<br/>General purpose"]
        SP["sp (r13)<br/>Stack pointer"]
        LR["lr (r14)<br/>Link register"]
        PC["pc (r15)<br/>Program counter"]
        XPSR["xpsr (16)<br/>Combined PSR"]
    end
    
    subgraph SpecialRegs["Special Registers"]
        MSP["msp (17)<br/>Main Stack Pointer"]
        PSP["psp (18)<br/>Process Stack Pointer"]
        CONTROL["control/primask/basepri/faultmask<br/>Packed in 32-bit container"]
    end
    
    subgraph FPURegs["FPU Registers"]
        D0D15["d0-d15<br/>64-bit double precision"]
        FPSCR["fpscr<br/>FP status/control"]
    end
    
    subgraph ARMv8MRegs["ARMv8-M TrustZone"]
        MSP_S["msp_s/msp_ns<br/>Secure/Non-secure MSP"]
        PSP_S["psp_s/psp_ns<br/>Secure/Non-secure PSP"]
        MSPLIM["msplim_s/msplim_ns<br/>Stack limit registers"]
        VPR["vpr<br/>Vector Predication Status and Control Register"]
    end
    
    RegList --> CoreRegs
    RegList --> SpecialRegs
    RegList --> FPURegs
    RegList --> ARMv8MRegs
```

Sources: [src/target/armv7m.c:800-878](), [src/target/armv7m.c:98-188]()

### Register Packing

Several special-purpose registers are "packed" into 32-bit container registers because the hardware reads/writes them as a group. This is defined in the `ARMV7M_PMSK_BPRI_FLTMSK_CTRL` container register:

| Byte Offset | Register | Bits |
|-------------|----------|------|
| 0 | PRIMASK | 1 bit |
| 1 | BASEPRI | 8 bits |
| 2 | FAULTMASK | 1 bit |
| 3 | CONTROL | 3 bits |

The function `armv7m_map_reg_packing()` at [src/target/armv7m.c:321-344]() maps individual register IDs to their container register and byte offset.

When reading a packed register like `PRIMASK`, OpenOCD:
1. Checks if the container register is cached
2. If not, reads the container via DCRSR/DCRDR
3. Extracts the appropriate byte(s) from the container into the specific register's value

Sources: [src/target/armv7m.c:321-344](), [src/target/armv7m.c:346-414]()

### Register Access Operations

The register cache provides several operations:

**armv7m_get_core_reg()** [src/target/armv7m.c:244-257]() - Called by GDB or user commands to read a register. Delegates to `armv7m_read_core_reg()`.

**armv7m_read_core_reg()** [src/target/armv7m.c:346-414]() - Handles the actual register read, including:
- Unpacking from container registers for 8-bit registers
- Calling `armv7m->load_core_reg_u32()` for direct register access
- Reading 64-bit FPU registers as two 32-bit halves

**armv7m_set_core_reg()** [src/target/armv7m.c:259-272]() - Called when user modifies a register. Marks register as dirty but doesn't immediately flush to hardware.

**armv7m_write_core_reg()** [src/target/armv7m.c:417-491]() - Flushes dirty register to hardware:
- Packs 8-bit registers into their container
- Calls `armv7m->store_core_reg_u32()` for direct register access
- Writes 64-bit FPU registers as two 32-bit halves

**armv7m_restore_context()** [src/target/armv7m.c:196-221]() - Called before resuming execution. Writes all dirty registers to hardware in descending order (important for proper packing of special registers).

Sources: [src/target/armv7m.c:196-491]()

## High-Level Adapter (HLA) Support

High-Level Adapters like ST-Link, CMSIS-DAP v1 (HID), and some other USB debug adapters provide a simplified firmware interface that abstracts away the low-level DAP operations. Instead of OpenOCD directly manipulating AP registers, the adapter firmware implements higher-level operations like "read register", "write memory", "halt", "step", and "run".

**HLA vs Direct DAP Access**

```mermaid
graph TB
    subgraph Direct["Direct DAP Access (e.g., CMSIS-DAP v2)"]
        OCD1["OpenOCD cortex_m.c"]
        ADI1["arm_adi_v5.c<br/>DAP operations"]
        SWD1["adi_v5_swd.c<br/>SWD protocol"]
        Adapter1["USB Adapter<br/>Raw SWD/JTAG"]
        
        OCD1 --> ADI1
        ADI1 --> SWD1
        SWD1 --> Adapter1
    end
    
    subgraph HLA["HLA (e.g., ST-Link, CMSIS-DAP v1)"]
        OCD2["OpenOCD hla_target.c"]
        HLAIf["hla_interface<br/>hla_layout->api"]
        Adapter2["USB Adapter<br/>High-level firmware"]
        
        OCD2 --> HLAIf
        HLAIf --> Adapter2
        
        Note2["No direct DAP access<br/>Firmware handles register<br/>access, memory ops, etc."]
    end
    
    Adapter1 -.SWD/JTAG.-> Target1["Cortex-M Target"]
    Adapter2 -.Firmware Protocol.-> Target2["Cortex-M Target"]
```

Sources: [src/target/hla_target.c:1-684]()

### HLA Target Implementation

The HLA target is implemented in `hla_target.c` and uses the same `cortex_m_common` and `armv7m_common` structures as the direct access implementation, but sets `armv7m->is_hla_target = true` to indicate the difference.

Key differences in HLA implementation:

**Register Access**: Instead of using DCRSR/DCRDR, HLA uses adapter firmware calls:
- `adapter_load_core_reg_u32()` [src/target/hla_target.c:44-49]() calls `adapter->layout->api->read_reg()`
- `adapter_store_core_reg_u32()` [src/target/hla_target.c:51-56]() calls `adapter->layout->api->write_reg()`

**Polling**: `adapter_poll()` [src/target/hla_target.c:285-326]() calls `adapter->layout->api->state()` to get target state, rather than reading DHCSR directly.

**Halt/Resume/Step**: These operations are delegated to adapter firmware:
- `adapter_halt()` [src/target/hla_target.c:412-435]() calls `api->halt()`
- `adapter_resume()` [src/target/hla_target.c:437-526]() calls `api->run()` 
- `adapter_step()` [src/target/hla_target.c:528-590]() calls `api->step()`

**Memory Access**: Direct delegation to adapter firmware:
- `adapter_read_memory()` [src/target/hla_target.c:592-605]() calls `api->read_mem()`
- `adapter_write_memory()` [src/target/hla_target.c:607-620]() calls `api->write_mem()`

Sources: [src/target/hla_target.c:44-620]()

### HLA Limitations

Because HLA adapters abstract the DAP layer, certain advanced features are not available:

1. **No direct AP access**: Cannot configure MEM-AP settings like CSW or TAR autoincrement
2. **No multi-core debugging**: Most HLA adapters support only a single target
3. **Limited breakpoint control**: Some adapters may not support all FPB features
4. **No low-level debug**: Cannot read/write arbitrary debug component registers

However, HLA provides benefits:
- Simpler hardware (firmware handles complexity)
- Faster for basic operations (firmware optimized for common cases)
- Lower USB bandwidth (firmware coalesces operations)

Sources: [src/target/armv7m.h:244-246]()

## Interrupt Masking Modes

Cortex-M supports masking interrupts during debug via the `C_MASKINTS` bit in DHCSR. OpenOCD provides configurable interrupt masking behavior through `isrmasking_mode`:

**Interrupt Masking Modes**

| Mode | Description | When Applied |
|------|-------------|--------------|
| `auto` | Automatically mask for single-step, unmask for run | Most predictable for users |
| `on` | Always mask interrupts while halted | Useful for critical debugging |
| `off` | Never mask interrupts | Useful for debugging interrupt handlers |
| `steponly` | Mask only during single-step | Hybrid approach |

Sources: [src/target/cortex_m.h:264-269]()

The masking logic is implemented in three functions:
- `cortex_m_set_maskints_for_halt()` [src/target/cortex_m.c:473-495]()
- `cortex_m_set_maskints_for_run()` [src/target/cortex_m.c:497-517]()
- `cortex_m_set_maskints_for_step()` [src/target/cortex_m.c:519-539]()

### MASKINTS Erratum

Some early Cortex-M3 cores have an erratum where setting `C_MASKINTS` while clearing `C_HALT` does not prevent already-pending interrupts from executing. OpenOCD works around this by setting `C_MASKINTS` before clearing `C_HALT` when the erratum is present (detected and stored in `cortex_m->maskints_erratum`).

The workaround is applied in `cortex_m_single_step_core()` at [src/target/cortex_m.c:569-577]():

```c
/* Mask interrupts before clearing halt, if not done already. This avoids
 * Erratum 377497 (fixed in r1p0) where setting MASKINTS while clearing
 * HALT can put the core into an unknown state.
 */
if (!(cortex_m->dcb_dhcsr & C_MASKINTS)) {
    retval = cortex_m_write_debug_halt_mask(target, C_MASKINTS, 0);
    if (retval != ERROR_OK)
        return retval;
}
```

Sources: [src/target/cortex_m.c:564-587](), [src/target/cortex_m.h:310]()

## Exception Handling and Vector Catch

When the processor enters an exception handler, the xPSR register contains the exception number in bits [8:0]. OpenOCD uses this to determine the current exception context and can optionally halt on specific exceptions via DEMCR vector catch configuration.

**Exception Number Mapping**

```mermaid
graph LR
    subgraph SystemExceptions["System Exceptions (0-15)"]
        E0["0: Thread mode"]
        E1["1: Reserved"]
        E2["2: NMI"]
        E3["3: HardFault"]
        E4["4: MemManage"]
        E5["5: BusFault"]
        E6["6: UsageFault"]
        E7["7: SecureFault"]
        E11["11: SVCall"]
        E12["12: DebugMonitor"]
        E14["14: PendSV"]
        E15["15: SysTick"]
    end
    
    subgraph ExternalInt["External Interrupts (16-511)"]
        E16["16+: Vendor-specific IRQs"]
    end
```

When halted, `cortex_m_debug_entry()` examines xPSR to determine the execution mode:

```c
/* Are we in an exception handler */
if (xpsr & 0x1FF) {
    armv7m->exception_number = (xpsr & 0x1FF);
    arm->core_mode = ARM_MODE_HANDLER;
    arm->map = armv7m_msp_reg_map;
} else {
    // Thread mode - check CONTROL register for MSP/PSP
}
```

If in an exception, `cortex_m_examine_exception_reason()` at [src/target/cortex_m.c:733-807]() reads fault status registers (HFSR, CFSR, etc.) to provide detailed information about the exception cause.

Sources: [src/target/cortex_m.c:908-930](), [src/target/cortex_m.c:733-807](), [src/target/armv7m.c:43-48]()

## Reset Configuration

Cortex-M supports two software reset mechanisms:

1. **SYSRESETREQ** (System Reset Request): Full system reset including peripherals. Requested via AIRCR.SYSRESETREQ bit.
2. **VECTRESET** (Local Reset): Resets only the processor core, not peripherals. Requested via AIRCR.VECTRESET bit.

OpenOCD defaults to SYSRESETREQ but allows configuration via `cortex_m->soft_reset_config`. The reset is performed in `cortex_m_assert_reset()` at [src/target/cortex_m.c:1234-1316]().

**Reset Sequence**

```mermaid
sequenceDiagram
    participant User
    participant OpenOCD
    participant DHCSR as "DHCSR<br/>Debug Control"
    participant DEMCR as "DEMCR<br/>Exception Control"
    participant AIRCR as "AIRCR<br/>App Int/Reset"
    participant Target
    
    User->>OpenOCD: reset halt
    
    OpenOCD->>DHCSR: Write C_DEBUGEN
    Note over OpenOCD,DHCSR: Enable debug
    
    OpenOCD->>DEMCR: Write VC_CORERESET | TRCENA
    Note over OpenOCD,DEMCR: Catch reset vector
    
    OpenOCD->>AIRCR: Write VECTKEY | SYSRESETREQ
    Note over OpenOCD,AIRCR: Request system reset
    
    AIRCR->>Target: Reset
    Target->>DHCSR: Set S_RESET_ST
    
    OpenOCD->>DHCSR: Poll, detect S_RESET_ST
    OpenOCD->>OpenOCD: cortex_m_endreset_event()
    Note over OpenOCD: Restore debug state
    
    OpenOCD->>Target: Halted at reset vector
```

Sources: [src/target/cortex_m.c:1234-1316](), [src/target/cortex_m.h:259-262]()

## SMP (Symmetric Multi-Processing) Support

When multiple Cortex-M cores are configured as an SMP group (e.g., dual-core MCUs), OpenOCD coordinates their debugging to provide a unified debugging experience. When one core halts, OpenOCD can optionally halt all other cores in the SMP group.

The SMP-specific polling logic in `cortex_m_poll_smp()` at [src/target/cortex_m.c:1166-1232]():

1. Poll each core individually
2. If any core has `smp_halt_event_postponed` set, halt all other cores
3. Re-poll all cores to ensure they're all halted
4. Fire `TARGET_EVENT_HALTED` for all cores

Sources: [src/target/cortex_m.c:1127-1232]()

## Cortex-M7 Erratum 3092511

Cortex-M7 has an erratum where a breakpoint occurring simultaneously with an exception can cause the core to halt at an incorrect address. OpenOCD detects this condition and automatically resumes execution to let the core reach the correct halt point.

Detection logic in `cortex_m_erratum_check_breakpoint()` at [src/target/cortex_m.c:812-843]():

1. Check if PC has a breakpoint (either in OpenOCD's list or embedded in code as BKPT instruction)
2. If no breakpoint is found at the halt PC, and NVIC_DFSR indicates both breakpoint and exception, this is the erratum
3. Return `ERROR_TARGET_HALTED_DO_RESUME` to signal automatic resume

The poll handler in `cortex_m_poll_one()` at [src/target/cortex_m.c:1052-1072]() handles this return code by resuming the target without notifying the user.

Sources: [src/target/cortex_m.c:812-843](), [src/target/cortex_m.c:1052-1072](), [src/target/cortex_m.h:313-314]()

## Target Type Registration

The Cortex-M target type is registered with OpenOCD's target framework via `struct target_type` at [src/target/cortex_m.c:2669-2719](). This structure defines all the polymorphic operations that the generic target layer can invoke:

**Key Target Operations**

| Operation | Cortex-M Implementation |
|-----------|------------------------|
| `init_target` | `cortex_m_init_target()` |
| `examine` | `cortex_m_examine()` |
| `poll` | `cortex_m_poll()` |
| `halt` | `cortex_m_halt()` |
| `resume` | `cortex_m_resume()` |
| `step` | `cortex_m_step()` |
| `assert_reset` | `cortex_m_assert_reset()` |
| `deassert_reset` | `cortex_m_deassert_reset()` |
| `read_memory` | `cortex_m_read_memory()` |
| `write_memory` | `cortex_m_write_memory()` |
| `add_breakpoint` | `cortex_m_add_breakpoint()` |
| `add_watchpoint` | `cortex_m_add_watchpoint()` |
| `run_algorithm` | `armv7m_run_algorithm()` |

For HLA targets, a parallel `hla_target` type is registered at [src/target/hla_target.c:645-684]() with adapter-specific implementations.

Sources: [src/target/cortex_m.c:2669-2719](), [src/target/hla_target.c:645-684]()

---

