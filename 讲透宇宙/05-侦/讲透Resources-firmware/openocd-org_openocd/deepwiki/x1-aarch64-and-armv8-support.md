<!-- source: DeepWiki mcp.deepwiki.com · repo openocd-org/openocd · extra page AArch64 and ARMv8 Support · fetched 2026-11-16 -->

# AArch64 and ARMv8 Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/target/aarch64.c](src/target/aarch64.c)
- [src/target/armv8.c](src/target/armv8.c)
- [src/target/armv8.h](src/target/armv8.h)
- [src/target/armv8_cache.c](src/target/armv8_cache.c)
- [src/target/armv8_cache.h](src/target/armv8_cache.h)
- [src/target/armv8_dpm.c](src/target/armv8_dpm.c)
- [src/target/armv8_dpm.h](src/target/armv8_dpm.h)
- [src/target/armv8_opcodes.c](src/target/armv8_opcodes.c)
- [src/target/armv8_opcodes.h](src/target/armv8_opcodes.h)

</details>



This page details OpenOCD's support for ARMv8-A and ARMv8-R architectures, covering debugging in both AArch64 and AArch32 execution states. It explains the implementation of the ARMv8 Debug Programmers' Model (DPM), interaction with key debug registers like PRSR, DSCR, ITR, and DTRRX, CTI-based synchronization for Symmetric Multi-Processing (SMP), Exception Level (EL0-EL3) switching, virtual-to-physical address translation using ATS instructions, and ARMv8 cache maintenance operations.

## ARMv8 Debug Programmers' Model (DPM)

OpenOCD implements the ARMv8 Debug Programmers' Model (DPM) to interact with ARMv8-A/R cores. The core DPM functionality for ARMv8 is encapsulated within the `armv8_dpm` structure and its associated functions [src/target/armv8_dpm.c]().

The `armv8_dpm_setup` and `armv8_dpm_initialize` functions are responsible for setting up and initializing the DPM for an ARMv8 target [src/target/armv8_dpm.h:24-25]().

### Debug Registers

Key debug registers used in the ARMv8 DPM include:

*   **DSCR (Debug Status and Control Register)**: This register provides information about the debug state of the core and allows control over debug features. It contains bits indicating debug status, error conditions, current Exception Level (EL), and DTR (Debug Transfer Register) status [src/target/armv8_dpm.h:36-54](). The `dpmv8_dpm_prepare` function reads the DSCR to ensure the `ITE` (Instruction Transfer Enable) bit is set before executing DPM operations [src/target/armv8_dpm.c:153-174]().
*   **PRSR (Processor Debug Status Register)**: Provides status information about the processor, including power-up status, sticky reset flags, and halt status [src/target/armv8_dpm.h:96-110](). The `aarch64_read_prsr` function reads this register and updates the `sticky_reset` flag in the `armv8_common` structure [src/target/aarch64.c:196-207]().
*   **ITR (Instruction Transfer Register)**: Used to inject instructions into the target core for execution. The `dpmv8_exec_opcode` function writes opcodes to this register [src/target/armv8_dpm.c:225-227]().
*   **DTRRX/DTRTX (Debug Transfer Register Receive/Transmit)**: These registers are used for data transfer between the debugger and the target. `dpmv8_write_dcc` and `dpmv8_read_dcc` (and their 64-bit counterparts) handle data transfer via these registers [src/target/armv8_dpm.c:57-151]().

Sources: [src/target/armv8_dpm.c:57-174](), [src/target/armv8_dpm.h:24-25](), [src/target/armv8_dpm.h:36-54](), [src/target/armv8_dpm.h:96-110](), [src/target/aarch64.c:196-207]()

### Execution State and Exception Levels

The ARMv8 architecture supports multiple Exception Levels (EL0-EL3) and execution states (AArch64 and AArch32).

*   **Execution State**: The `armv8_dpm_get_core_state` function determines the current execution state (AArch64 or ARM/AArch32) based on the DSCR register [src/target/armv8_dpm.c:39-53](). This is crucial for selecting the correct instruction set for injected opcodes, as handled by `armv8_select_opcodes` [src/target/armv8_opcodes.c:75-81]().
*   **Exception Level Switching**: OpenOCD can switch the target's Exception Level using `armv8_dpm_modeswitch` [src/target/armv8_dpm.h:28](). This function is used, for example, when accessing system control registers that are EL-specific, as seen in `aarch64_restore_system_control_reg` [src/target/aarch64.c:106-107](). The `armv8_mode_name` function provides string representations for various ARM modes, including the AArch64 EL modes [src/target/armv8.c:36-116]().

#### ARMv8 Modes and PSR Values

The following table lists the ARMv8 modes and their corresponding Program Status Register (PSR) values, as defined in `armv8_mode_data`:

| Mode Name | PSR Value | Description |
| :-------- | :-------- | :---------- |
| USR | `ARM_MODE_USR` | User Mode |
| FIQ | `ARM_MODE_FIQ` | Fast Interrupt Request Mode |
| IRQ | `ARM_MODE_IRQ` | Interrupt Request Mode |
| SVC | `ARM_MODE_SVC` | Supervisor Mode |
| MON | `ARM_MODE_MON` | Monitor Mode |
| ABT | `ARM_MODE_ABT` | Abort Mode |
| HYP | `ARM_MODE_HYP` | Hypervisor Mode |
| UND | `ARM_MODE_UND` | Undefined Instruction Mode |
| SYS | `ARM_MODE_SYS` | System Mode |
| EL0T | `ARMV8_64_EL0T` | AArch64 EL0, SP_EL0 |
| EL1T | `ARMV8_64_EL1T` | AArch64 EL1, SP_EL0 |
| EL1H | `ARMV8_64_EL1H` | AArch64 EL1, SP_EL1 |
| EL2T | `ARMV8_64_EL2T` | AArch64 EL2, SP_EL0 |
| EL2H | `ARMV8_64_EL2H` | AArch64 EL2, SP_EL2 |
| EL3T | `ARMV8_64_EL3T` | AArch64 EL3, SP_EL0 |
| EL3H | `ARMV8_64_EL3H` | AArch64 EL3, SP_EL3 |

Sources: [src/target/armv8.c:36-116](), [src/target/armv8_dpm.c:39-53](), [src/target/armv8_opcodes.c:75-81](), [src/target/aarch64.c:106-107]()

## SMP Halt/Resume Synchronization

For Symmetric Multi-Processing (SMP) systems, OpenOCD uses CTI (Cross-Trigger Interface) for synchronized halt and resume operations. The `aarch64_private_config` structure includes a pointer to an `arm_cti` instance [src/target/aarch64.c:36-39]().

The `aarch64_poll_smp` function is responsible for polling the SMP status of the target [src/target/aarch64.c:41-42](). The presence of `arm_cti` in the `aarch64_private_config` and `armv8_common` structures [src/target/aarch64.c:38](), [src/target/armv8.h:207]() indicates its role in SMP synchronization.

Sources: [src/target/aarch64.c:36-39](), [src/target/aarch64.c:41-42](), [src/target/armv8.h:207]()

## Virtual-to-Physical Address Translation

OpenOCD supports virtual-to-physical address translation on ARMv8 targets, which is crucial for debugging systems with an active Memory Management Unit (MMU). The `aarch64_virt2phys` function performs this translation [src/target/aarch64.c:54-55]().

The translation process involves reading MMU-related system registers, such as `TCR_ELx` (Translation Control Register) and `TTBRx_ELx` (Translation Table Base Register), to determine the virtual and physical address sizes and the base address of the translation tables [src/target/armv8.c:186-252](). The `armv8_read_ttbcr` function handles reading these registers for different Exception Levels [src/target/armv8.c:186-268]().

The `armv8_mmu_common` structure within `armv8_common` stores MMU configuration, including `ttbr1_used`, `ttbr0_mask`, `ttbcr`, `ttbr_mask`, and `ttbr_range` [src/target/armv8.h:171-177](). The `aarch64_mmu_modify` function can enable or disable the MMU by modifying the `SCTLR_ELx` (System Control Register) [src/target/aarch64.c:120-194]().

### MMU Data Flow

The following diagram illustrates the data flow for virtual-to-physical address translation:

```mermaid
graph TD
    A["Target Request: Virtual Address"] --> B{aarch64_virt2phys()};
    B --> C{aarch64_mmu_modify(enable=true)};
    C --> D{"Read SCTLR_ELx (System Control Register)"};
    D --> E{"Modify SCTLR_ELx to enable MMU"};
    E --> F{"Write SCTLR_ELx"};
    F --> G{armv8_read_ttbcr()};
    G --> H{"Read TCR_ELx (Translation Control Register) and TTBRx_ELx (Translation Table Base Register)"};
    H --> I{"Parse TCR_ELx for VA/PA sizes, page size"};
    I --> J{"Store MMU config in armv8_mmu_common"};
    J --> K{"Perform ATS instruction for translation"};
    K --> L["Physical Address"];
    L --> M{aarch64_mmu_modify(enable=false)};
    M --> N{"Modify SCTLR_ELx to disable MMU"};
    N --> O{"Write SCTLR_ELx"};
```
Sources: [src/target/aarch64.c:54-55](), [src/target/aarch64.c:120-194](), [src/target/armv8.c:186-268](), [src/target/armv8.h:171-177]()

## ARMv8 Cache Maintenance Operations

OpenOCD provides support for ARMv8 cache maintenance operations, which are essential for ensuring data consistency during debugging. These operations are managed through the `armv8_cache_common` structure [src/target/armv8.h:153-168]().

Key cache maintenance functions include:

*   `armv8_cache_d_inner_clean_inval_all`: Cleans and invalidates all data caches across all levels [src/target/armv8_cache.c:72-102]().
*   `armv8_cache_d_inner_flush_virt`: Cleans and invalidates data cache lines corresponding to a virtual address range [src/target/armv8_cache.c:104-141](). This uses the `DC CIVAC` (Data Cache Clean and Invalidate by Virtual Address to PoC) instruction [src/target/armv8_cache.c:125-127]().
*   `armv8_cache_i_inner_clean_inval_all`: Invalidates all instruction caches [src/target/armv8_cache.c:143-171](). This uses the `IC IALLU` (Instruction Cache Invalidate All to PoU) instruction [src/target/armv8_cache.c:158]().
*   `armv8_cache_i_inner_inval_virt`: Invalidates instruction cache lines corresponding to a virtual address range [src/target/armv8_cache.c:173-209](). This uses the `IC IVAU` (Instruction Cache Invalidate by Virtual Address to PoU) instruction [src/target/armv8_cache.c:193-195]().

These operations are performed by injecting specific ARMv8 opcodes using the DPM's `instr_write_data_r0_64` or `instr_execute` functions [src/target/armv8_cache.c:58-60](), [src/target/armv8_cache.c:126-128](), [src/target/armv8_cache.c:158-159](), [src/target/armv8_cache.c:193-195]().

The `armv8_handle_inner_cache_info_command` function can display detailed cache information, including line length, associativity, number of sets, and cache size for each level [src/target/armv8_cache.c:211-252]().

### Cache Maintenance Operations and Code Entities

The following diagram illustrates the relationship between cache maintenance operations and the corresponding code entities:

```mermaid
graph TD
    subgraph "OpenOCD Commands"
        A["cache flush_all_data"] --> B{_armv8_flush_all_data()};
        C["cache flush_data_virt <addr> <size>"] --> D{armv8_cache_d_inner_flush_virt()};
        E["cache invalidate_all_instruction"] --> F{_armv8_invalidate_all_instruction()};
        G["cache invalidate_instruction_virt <addr> <size>"] --> H{armv8_cache_i_inner_inval_virt()};
        I["cache info"] --> J{armv8_handle_inner_cache_info_command()};
    end

    subgraph "ARMv8 Cache Functions"
        B --> K{armv8_cache_d_inner_clean_inval_all()};
        K --> L{armv8_cache_d_inner_flush_level()};
        D --> M{armv8_cache_d_inner_flush_virt()};
        F --> N{armv8_cache_i_inner_clean_inval_all()};
        H --> O{armv8_cache_i_inner_inval_virt()};
    end

    subgraph "ARMv8 DPM Interface"
        P{dpm->instr_write_data_r0(DCCISW)};
        Q{dpm->instr_write_data_r0_64(DCCIVAC)};
        R{dpm->instr_execute(ICIALLU)};
        S{dpm->instr_write_data_r0_64(ICIVAU)};
        L --> P;
        M --> Q;
        N --> R;
        O --> S;
    end

    subgraph "ARMv8 Opcodes"
        T[ARMV8_OPC_DCCISW];
        U[ARMV8_OPC_DCCIVAC];
        V[ARMV8_OPC_ICIALLU];
        W[ARMV8_OPC_ICIVAU];
        P --> T;
        Q --> U;
        R --> V;
        S --> W;
    end

    subgraph "ARMv8 Common Structure"
        X[armv8_common.armv8_mmu.armv8_cache];
    end

    K --> X;
    M --> X;
    N --> X;
    O --> X;
    J --> X;
```
Sources: [src/target/armv8_cache.c:72-102](), [src/target/armv8_cache.c:104-141](), [src/target/armv8_cache.c:143-171](), [src/target/armv8_cache.c:173-209](), [src/target/armv8_cache.c:211-252](), [src/target/armv8.h:153-168]()

---

