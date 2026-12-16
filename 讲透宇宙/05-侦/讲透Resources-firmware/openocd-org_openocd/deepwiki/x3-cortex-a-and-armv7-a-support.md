<!-- source: DeepWiki mcp.deepwiki.com · repo openocd-org/openocd · extra page Cortex-A and ARMv7-A Support · fetched 2026-11-16 -->

# Cortex-A and ARMv7-A Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/target/aarch64.h](src/target/aarch64.h)
- [src/target/arm_coresight.h](src/target/arm_coresight.h)
- [src/target/arm_dpm.c](src/target/arm_dpm.c)
- [src/target/arm_dpm.h](src/target/arm_dpm.h)
- [src/target/armv7a.c](src/target/armv7a.c)
- [src/target/armv7a.h](src/target/armv7a.h)
- [src/target/armv7a_cache.c](src/target/armv7a_cache.c)
- [src/target/armv7a_cache.h](src/target/armv7a_cache.h)
- [src/target/armv7a_cache_l2x.c](src/target/armv7a_cache_l2x.c)
- [src/target/armv7a_cache_l2x.h](src/target/armv7a_cache_l2x.h)
- [src/target/cortex_a.c](src/target/cortex_a.c)
- [src/target/cortex_a.h](src/target/cortex_a.h)

</details>



This document explains OpenOCD's support for ARM Cortex-A series processors, specifically focusing on the ARMv7-A architecture. It covers the debug architecture, implementation details, and key features specific to debugging Cortex-A cores. For information about Cortex-M series support, see [4.2.1. Cortex-M and ARMv7-M Support](). For ARMv8/AArch64 support, see [4.2.4. AArch64 and ARMv8 Support]().

## Architecture Overview

OpenOCD interacts with Cortex-A processors through ARM's CoreSight debug architecture, using either JTAG or Serial Wire Debug (SWD) as transport protocols. The debug interface is layered on top of the ARM Debug Interface version 5 (ADIv5), which provides a standard way to access debug registers and processor memory.

```mermaid
graph TD
    subgraph "Host System"
        OpenOCD["OpenOCD"]
    end

    subgraph "Debug Interface"
        JTAG["JTAG Interface"]
        SWD["SWD Interface"]
    end

    subgraph "Debug Access"
        DP["Debug Port (DP)"]
        AP["Access Port (AP)"]
        MEM_AP["Memory AP"]
    end

    subgraph "Cortex-A Processor"
        CPUDBG["CPU Debug Registers"]
        MMU["MMU"]
        L1Cache["L1 Cache"]
        L2Cache["L2 Cache"]
        Core["Cortex-A Core"]
    end

    OpenOCD --> JTAG
    OpenOCD --> SWD
    JTAG --> DP
    SWD --> DP
    DP --> AP
    AP --> MEM_AP
    MEM_AP --> CPUDBG
    CPUDBG --> Core
    MEM_AP --> MMU
    MEM_AP --> L1Cache
    MEM_AP --> L2Cache
```

Sources: [src/target/arm_adi_v5.c](), [src/target/cortex_a.c](), [src/jtag/swd.h]()

## Implementation Structure

The Cortex-A support in OpenOCD is built upon several layers of abstraction, with each higher layer containing and specializing the functionality of lower ones.

```mermaid
graph TD
    subgraph "Target Hierarchy"
        target["struct target"]
        arm["struct arm"]
        armv7a_common["struct armv7a_common"]
        cortex_a_common["struct cortex_a_common"]
    end

    subgraph "Debug Components"
        arm_dpm["struct arm_dpm (Debug Programmers' Model)"]
        adiv5_ap["struct adiv5_ap (ADIv5 Debug Access Port)"]
        cpudbg_dscr["CPUDBG_DSCR (Debug Status and Control Register)"]
        cortex_a_brp["struct cortex_a_brp (Hardware Breakpoints)"]
        cortex_a_wrp["struct cortex_a_wrp (Watchpoints)"]
        armv7a_cache_common["struct armv7a_cache_common (Cache Control)"]
        armv7a_mmu_common["struct armv7a_mmu_common (MMU Support)"]
    end

    target --> arm
    arm --> armv7a_common
    armv7a_common --> cortex_a_common
    
    cortex_a_common --> arm_dpm
    cortex_a_common --> cpudbg_dscr
    cortex_a_common --> cortex_a_brp
    cortex_a_common --> cortex_a_wrp
    armv7a_common --> armv7a_cache_common
    armv7a_common --> armv7a_mmu_common
    armv7a_common --> adiv5_ap
```

Sources: [src/target/cortex_a.h:70-102](), [src/target/armv7a.h:87-118]()

## Supported Processors

OpenOCD supports the following Cortex-A processor families:

| Processor | Part Number | Key Features |
|-----------|-------------|--------------|
| Cortex-A5 | 0xC05 | Low-power application processor |
| Cortex-A7 | 0xC07 | Energy-efficient application processor |
| Cortex-A8 | 0xC08 | Single-core application processor |
| Cortex-A9 | 0xC09 | Multi-core application processor |
| Cortex-A15 | 0xC0F | High-performance application processor |

Sources: [src/target/cortex_a.h:24-29]()

## Debug Features

### ARM Debug Interface (ADIv5)

The ARM Debug Interface v5 (ADIv5) provides the foundation for debugging Cortex-A processors. It defines the protocol for communicating with the debug hardware.

Key components:
- **Debug Port (DP)**: Entry point for debug access, connects to JTAG or SWD
- **Access Ports (AP)**: Provide access to system resources
- **Memory Access Port (MEM-AP)**: Special AP type for accessing memory and memory-mapped registers

Sources: [src/target/arm_adi_v5.c:21-48](), [src/target/arm_adi_v5.h:15-48]()

### Debug Programmers' Model (DPM)

The Debug Programmers' Model (DPM) for ARMv6 and ARMv7 is defined by Part C (Debug Architecture) of the ARM Architecture Reference Manual. In OpenOCD, DPM operations are abstracted through the `struct arm_dpm` interface [src/target/arm_dpm.h:47-156]() to share code and minimize differences in debug behavior between cores.

The DPM handles:
- Debug mode entry and exit
- Register access in debug mode
- Memory access in debug mode
- Instruction execution in debug mode

The `arm_dpm_modeswitch` function [src/target/arm_dpm.c:144-165]() is used to temporarily change the core mode (e.g., to SVC mode for memory access) and `arm_dpm_read_reg` [src/target/arm_dpm.c:205-260]() and `arm_dpm_write_dirty_registers` [src/target/arm_dpm.c:300-309]() handle register I/O.

#### ITR/DTR Instruction Execution

Instruction Transfer Register (ITR) and Data Transfer Register (DTR) are used for executing instructions and transferring data to/from the target while in debug state.
- `instr_execute` [src/target/arm_dpm.h:59]() runs a single instruction.
- `instr_write_data_dcc` [src/target/arm_dpm.h:64-66]() and `instr_read_data_dcc` [src/target/arm_dpm.h:89-91]() are used for data transfer via the Debug Communications Channel (DCC).
- `instr_write_data_r0` [src/target/arm_dpm.h:71-73]() and `instr_read_data_r0` [src/target/arm_dpm.h:98-100]() are used for data transfer via R0.

Sources: [src/target/arm_dpm.c:21-32](), [src/target/arm_dpm.h:47-156]()

#### DSCR/DRCR Registers

The Debug Status and Control Register (DSCR) and Debug Run Control Register (DRCR) are critical for controlling the debug state of the core.
- `CPUDBG_DSCR` [src/target/armv7a.h:136]() provides status information about the debug state and the reason for entering debug mode.
- `DSCR_CORE_HALTED` [src/target/arm_dpm.h:172]() indicates if the core is halted.
- `DSCR_ENTRY_MASK` [src/target/arm_dpm.h:174]() and `DSCR_ENTRY` [src/target/arm_dpm.h:197]() extract the debug entry reason.
- `CPUDBG_DRCR` [src/target/armv7a.h:137]() is used to request the core to halt or resume.

The `cortex_a_wait_dscr_bits` function [src/target/cortex_a.c:71]() polls the DSCR until specific bits are set, indicating a state change.

Sources: [src/target/armv7a.h:136-137](), [src/target/arm_dpm.h:169-212](), [src/target/cortex_a.c:71]()

### Breakpoints and Watchpoints

Cortex-A processors support hardware breakpoints and watchpoints through dedicated debug registers. OpenOCD manages these using the `cortex_a_brp` and `cortex_a_wrp` structures [src/target/cortex_a.h:55-68]().

- **Breakpoints**: Halt execution when a specified instruction address is reached.
    - `BVR` (Breakpoint Value Registers) [src/target/armv7a.h:150]() store the address.
    - `BCR` (Breakpoint Control Registers) [src/target/armv7a.h:151]() control the breakpoint's behavior (e.g., enable, context ID matching).
    - `cortex_a_set_breakpoint` [src/target/cortex_a.c:64]() and `cortex_a_unset_breakpoint` [src/target/cortex_a.c:69]() manage these.
- **Watchpoints**: Halt execution when a specified memory address is accessed.
    - `WVR` (Watchpoint Value Registers) [src/target/armv7a.h:152]() store the address.
    - `WCR` (Watchpoint Control Registers) [src/target/armv7a.h:153]() control the watchpoint's behavior (e.g., enable, access type, byte lane control).
    - `cortex_a_set_watchpoint` [src/target/cortex_a.c:662]() and `cortex_a_unset_watchpoint` [src/target/cortex_a.c:690]() manage these.

The number of available breakpoints (`nbp`) and watchpoints (`nwp`) is determined by the `DIDR` (Debug ID Register) [src/target/arm_dpm.h:51]() and stored in the `arm_dpm` structure.

```mermaid
graph TD
    subgraph "Breakpoint/Watchpoint Management"
        set_bp["cortex_a_set_breakpoint()"]
        unset_bp["cortex_a_unset_breakpoint()"]
        set_wp["cortex_a_set_watchpoint()"]
        unset_wp["cortex_a_unset_watchpoint()"]
    end

    subgraph "Hardware Registers"
        bvr["CPUDBG_BVR_BASE (Breakpoint Value Registers)"]
        bcr["CPUDBG_BCR_BASE (Breakpoint Control Registers)"]
wvr["CPUDBG_WVR_BASE (Watchpoint Value Registers)"]
wcr["CPUDBG_WCR_BASE (Watchpoint Control Registers)"]
    end

    set_bp --> bvr
    set_bp --> bcr
    unset_bp --> bcr
    set_wp --> wvr
    set_wp --> wcr
    unset_wp --> wcr
```

Sources: [src/target/cortex_a.c:583-631](), [src/target/cortex_a.h:54-67](), [src/target/armv7a.h:150-153]()

### Memory Management Unit (MMU)

Cortex-A processors include a Memory Management Unit (MMU) that translates virtual addresses to physical addresses. OpenOCD supports:

- Virtual-to-physical address translation via `cortex_a_virt2phys` [src/target/cortex_a.c:75]().
- MMU configuration reading via `cortex_a_mmu` [src/target/cortex_a.c:74]().
- MMU enable/disable during debugging via `cortex_a_mmu_modify` [src/target/cortex_a.c:74](). This involves modifying the CP15 control register [src/target/cortex_a.c:170-183]().
- Reading Translation Table Base Control Register (TTBCR) and Translation Table Base Registers (TTBR0/1) via `armv7a_read_ttbcr` [src/target/armv7a.c:118]().

The `armv7a_mmu_common` structure [src/target/armv7a.h:73-85]() stores MMU-related information, including the cached TTBCR and TTBR values. The `cortex_a_prep_memaccess` [src/target/cortex_a.c:112]() and `cortex_a_post_memaccess` [src/target/cortex_a.c:145]() functions manage the MMU state transitions for memory access operations.

Sources: [src/target/cortex_a.c:168-203](), [src/target/armv7a.c:118-180](), [src/target/armv7a.h:73-85]()

### Cache Management

Cortex-A processors have complex cache hierarchies, including L1 instruction and data caches, and often an L2 unified cache. OpenOCD provides functions to manage these caches. The `armv7a_cache_common` structure [src/target/armv7a.h:60-71]() holds cache configuration and status.

#### L1 Cache Operations

L1 cache operations are handled by functions in `src/target/armv7a_cache.c`.
- `armv7a_l1_i_cache_inval_all` [src/target/armv7a_cache.c:300]() invalidates the entire L1 instruction cache.
- `armv7a_l1_d_cache_clean_inval_all` [src/target/armv7a_cache.c:87]() cleans and invalidates the entire L1 data cache.
- `armv7a_l1_d_cache_inval_virt` [src/target/armv7a_cache.c:145]() invalidates L1 data cache lines for a virtual address range.
- `armv7a_l1_d_cache_clean_virt` [src/target/armv7a_cache.c:207]() cleans L1 data cache lines for a virtual address range.
- `armv7a_l1_d_cache_flush_virt` [src/target/armv7a_cache.c:249]() flushes (cleans and invalidates) L1 data cache lines for a virtual address range.

These operations typically involve writing to CP15 registers (e.g., `ARMV4_5_MCR(15, 0, 0, 7, 14, 2)` for DCCISW) [src/target/armv7a_cache.c:73-74]().

Sources: [src/target/armv7a_cache.c](), [src/target/armv7a_cache.h:14-22]()

#### L2 Cache Operations

L2 cache operations, particularly for ARM L2x0 controllers, are handled by functions in `src/target/armv7a_cache_l2x.c`.
- `arm7a_l2x_flush_all_data` [src/target/armv7a_cache_l2x.c:42]() cleans and invalidates the entire L2 cache.
- `armv7a_l2x_cache_flush_virt` [src/target/armv7a_cache_l2x.c:61]() flushes L2 cache lines for a virtual address range.
- `armv7a_l2x_cache_inval_virt` [src/target/armv7a_cache_l2x.c:96]() invalidates L2 cache lines for a virtual address range.
- `armv7a_l2x_cache_clean_virt` [src/target/armv7a_cache_l2x.c:131]() cleans L2 cache lines for a virtual address range.

These functions interact with the L2x0 controller's memory-mapped registers (e.g., `L2X0_CLEAN_INV_WAY` [src/target/armv7a_cache_l2x.h:38](), `L2X0_CLEAN_INV_LINE_PA` [src/target/armv7a_cache_l2x.h:37]()) via `target_write_phys_u32` [src/target/armv7a_cache_l2x.c:57]().

Sources: [src/target/armv7a_cache_l2x.c](), [src/target/armv7a_cache_l2x.h]()

### Symmetric Multi-Processing (SMP) Support

Many Cortex-A implementations are multicore designs. OpenOCD supports debugging multicore Cortex-A systems through:

- SMP (Symmetric Multiprocessing) support, managed by the `smp.h` module.
- Core identification through the `MPIDR` (Multiprocessor ID Register) [src/target/armv7a.c:232-271](). The `armv7a_read_mpidr` function [src/target/armv7a.c:232]() reads this register to determine core and cluster IDs.
- Synchronous halt and resume of multiple cores.
- Core-specific breakpoints.

In a multicore setup, commands can be directed to individual cores or applied to all cores simultaneously using the `foreach_smp_target` macro [src/target/smp.h:30]().

Sources: [src/target/cortex_a.c:662-728](), [src/target/armv7a.c:232-271](), [src/target/smp.h]()

## Debug Operations

### Initialization Sequence

When a Cortex-A target is initialized, OpenOCD performs the following steps:

1. Establish communication through JTAG or SWD.
2. Initialize the Debug Access Port (DAP).
3. Identify the processor type using `armv7a_read_midr` [src/target/armv7a.c:81]().
4. Configure breakpoint and watchpoint registers.
5. Setup the Debug Programming Model (DPM) using `arm_dpm_setup` [src/target/arm_dpm.c:400]().
6. Configure MMU and cache settings.

The `cortex_a_init_target` function [src/target/cortex_a.c:208-253]() orchestrates these steps.

Sources: [src/target/cortex_a.c:208-253](), [src/target/armv7a.c:81-116](), [src/target/arm_dpm.c:400]()

### Halting the Processor

To halt a Cortex-A core, OpenOCD:

1. Writes to the Debug Run Control Register (DRCR) to request a halt.
2. Waits for the core to enter halted state by polling the DSCR.
3. Saves the processor context (registers) using `cortex_a_save_context` [src/target/cortex_a.c:820]().
4. Analyzes the reason for the halt by reading the DSCR.

The `cortex_a_debug_entry` function [src/target/cortex_a.c:62]() is responsible for handling the entry into debug state.

Sources: [src/target/cortex_a.c:792-817](), [src/target/cortex_a.c:62]()

### Resuming the Processor

When resuming execution, OpenOCD:

1. Restores any modified registers using `cortex_a_restore_context` [src/target/cortex_a.c:63]().
2. Restores the CP15 control register via `cortex_a_restore_cp15_control_reg` [src/target/cortex_a.c:92]().
3. Removes the halt request through the Debug Run Control Register.
4. Waits for the core to exit the debug state.

Sources: [src/target/cortex_a.c:918-966](), [src/target/cortex_a.c:92]()

## Architecture-Specific Features

### CP15 Register Access

Cortex-A processors use coprocessor 15 (CP15) for system control registers. OpenOCD provides functions to:

- Read and write CP15 registers using `dpm_mrc` [src/target/arm_dpm.c:41]() and `dpm_mcr` [src/target/arm_dpm.c:88](). These are wrapped by `arm.mrc` and `arm.mcr` in `struct arm` [src/target/arm.h:200-201]().
- Save and restore CP15 state during debugging, specifically the `cp15_control_reg` [src/target/cortex_a.h:79]() and `cp15_dacr_reg` [src/target/cortex_a.h:85]().
- Modify CP15 registers to control MMU, cache, and other system features.

Sources: [src/target/cortex_a.c:90-105](), [src/target/arm_dpm.c:41-110]()

### Physical vs. Virtual Memory Access

Cortex-A support in OpenOCD allows accessing memory in two ways:

- **Physical access**: Bypasses the MMU. This is achieved by calling `cortex_a_mmu_modify(target, false)` [src/target/cortex_a.c:133]() to disable the MMU temporarily.
- **Virtual access**: Uses the MMU for address translation. This is the default mode, or enabled by `cortex_a_mmu_modify(target, true)` [src/target/cortex_a.c:124]().

The `cortex_a_prep_memaccess` [src/target/cortex_a.c:112]() and `cortex_a_post_memaccess` [src/target/cortex_a.c:145]() functions manage the MMU state transitions for memory operations.

Sources: [src/target/cortex_a.c:112-162]()

## Configuration Example

Here's a basic configuration example for a Cortex-A9 target:

```tcl
# Create a Cortex-A9 target
target create $_TARGETNAME cortex_a -chain-position $_CHIPNAME.dap -dbgbase 0x80010000

# Enable multicore support (if applicable)
$_TARGETNAME configure -smp 2

# Cortex-A9 specific settings
$_TARGETNAME configure -work-area-phys 0x10000000 -work-area-size 0x10000

# Use hardware reset
reset_config trst_and_srst

# Allow semihosting
$_TARGETNAME arm semihosting enable
```

Sources: [src/target/cortex_a.c:466-513]()

## Debug Command Examples

Common debug commands for Cortex-A targets:

```tcl
# Show processor state
cortex_a info

# Show MMU status
mmu status

# Show cache status
cache info

# Control MMU during debugging
mmu on
mmu off

# Manage caches during debugging
cache flush_all
```

Sources: [src/target/cortex_a.c:80-506]()

## Limitations and Known Issues

1.  Hardware breakpoints are limited in number (typically 6-8 per core), as indicated by `dpm->nbp` [src/target/arm_dpm.h:137]().
2.  Watchpoint support is limited (typically 2-4 per core), as indicated by `dpm->nwp` [src/target/arm_dpm.h:138]().
3.  Some SoC-specific peripherals may not be accessible through standard debug interfaces.
4.  Performance during memory access can be slow, especially for large regions.
5.  Multicore debugging can exhibit race conditions in some situations.

Sources: [src/target/cortex_a.h:54-69](), [src/target/arm_dpm.h:137-138]()

---

