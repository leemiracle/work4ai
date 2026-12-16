<!-- source: DeepWiki mcp.deepwiki.com · repo openocd-org/openocd · page 4 Target Support · fetched 2026-11-16 -->

# Target Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/target/breakpoints.c](src/target/breakpoints.c)
- [src/target/breakpoints.h](src/target/breakpoints.h)
- [src/target/register.c](src/target/register.c)
- [src/target/register.h](src/target/register.h)
- [src/target/target.c](src/target/target.c)
- [src/target/target.h](src/target/target.h)
- [src/target/target_type.h](src/target/target_type.h)

</details>



This page provides an overview of OpenOCD's target abstraction layer, which enables debugging and programming support for diverse processor architectures. The target system defines a polymorphic interface (`struct target_type`) that allows OpenOCD to support multiple CPU architectures through a common API, while each target implementation provides architecture-specific functionality.

For detailed information about specific subsystems:
- Generic target management, state machine, events, and polling: see [Target Management Framework](#4.1)
- ARM-specific implementations (Cortex-M, Cortex-A, ARM7/9/11): see [ARM Architecture Support](#4.2)
- Flash programming operations that use targets: see [Flash Programming](#5)
- Server framework that connects GDB to targets: see [Server Framework and Client Interfaces](#2.2)

## Target Abstraction Architecture

OpenOCD uses a polymorphic design where each processor type implements the `struct target_type` interface. This allows the GDB server, command system, and flash subsystem to work with any supported CPU through a common API.

### Core Data Structures

**struct target** ([src/target/target.h:119-179]())

The `struct target` represents a single debug target instance. Key fields include:
- `type` - pointer to the target_type implementation
- `state` - current state (running, halted, reset, etc.)
- `breakpoints` / `watchpoints` - linked lists of active breakpoints
- `reg_cache` - register cache for this target
- `arch_info` - architecture-specific private data
- `smp_targets` - list for symmetric multiprocessing support
- `examined` - whether target has been probed and initialized

**struct target_type** ([src/target/target_type.h:27-174]())

This structure defines the polymorphic interface that each target implementation must provide. Key function pointers include:
- `poll()` - check target status
- `halt()` / `resume()` / `step()` - execution control
- `read_memory()` / `write_memory()` - memory access
- `add_breakpoint()` / `remove_breakpoint()` - debug features
- `examine()` - probe and initialize the target
- `get_gdb_reg_list()` - register definitions for GDB

### Target Type Polymorphism

```mermaid
graph TB
    subgraph "Generic Layer"
        target["struct target<br/>---<br/>type: target_type*<br/>state: enum<br/>breakpoints: list<br/>reg_cache: reg_cache*<br/>arch_info: void*"]
        target_type["struct target_type<br/>---<br/>name: char*<br/>poll: function*<br/>halt: function*<br/>resume: function*<br/>read_memory: function*<br/>write_memory: function*<br/>examine: function*"]
    end
    
    subgraph "Implementations"
        cortexm["cortexm_target<br/>---<br/>name: 'cortex_m'<br/>poll: cortex_m_poll<br/>halt: cortex_m_halt<br/>resume: cortex_m_resume"]
        cortexa["cortexa_target<br/>---<br/>name: 'cortex_a'<br/>poll: cortex_a_poll<br/>halt: cortex_a_halt"]
        arm7["arm7tdmi_target<br/>---<br/>name: 'arm7tdmi'<br/>poll: arm7_9_poll<br/>halt: arm7_9_halt"]
        riscv["riscv_target<br/>---<br/>name: 'riscv'<br/>poll: riscv_poll<br/>halt: riscv_halt"]
    end
    
    target -->|"type points to"| target_type
    target_type -.implemented by.-> cortexm
    target_type -.implemented by.-> cortexa
    target_type -.implemented by.-> arm7
    target_type -.implemented by.-> riscv
```

**Sources:** [src/target/target.h:119-179](), [src/target/target_type.h:27-174](), [src/target/target.c:75-115]()

### Target Registration and Discovery

All target types are registered in a static array `target_types[]` in [src/target/target.c:75-115]():

```c
static struct target_type *target_types[] = {
    &aarch64_target,
    &arcv2_target,
    &arm11_target,
    // ... 30+ target types
    &cortexm_target,
    &cortexa_target,
    // ...
};
```

Targets are created through TCL configuration scripts that specify the target type and parameters. The `target create` command instantiates a `struct target` with the specified `target_type`.

**Sources:** [src/target/target.c:75-115]()

## Supported Target Architectures

OpenOCD supports over 30 target types across multiple CPU families:

| Architecture Family | Target Types | Examples |
|-------------------|-------------|----------|
| **ARM Cortex** | `cortexm_target`, `cortexa_target`, `cortexr4_target` | Cortex-M0/M3/M4/M7, Cortex-A8/A9/A15, Cortex-R4 |
| **ARM Classic** | `arm7tdmi_target`, `arm9tdmi_target`, `arm920t_target`, `arm926ejs_target`, `arm11_target` | ARM7TDMI, ARM920T, ARM926EJ-S, ARM11 |
| **ARM Specialized** | `xscale_target`, `dragonite_target`, `fa526_target`, `feroceon_target` | XScale, Marvell processors |
| **ARM 64-bit** | `aarch64_target`, `armv8r_target` | ARMv8-A (Cortex-A53/57/72), ARMv8-R |
| **RISC-V** | `riscv_target` | RV32/RV64 cores |
| **MIPS** | `mips_m4k_target`, `mips_mips64_target` | MIPS32, MIPS64 |
| **ARC** | `arcv2_target` | ARC EM, ARC HS |
| **OR1K** | `or1k_target` | OpenRISC 1000 |
| **AVR** | `avr_target`, `avr32_ap7k_target` | AVR, AVR32 |
| **DSP** | `dsp563xx_target`, `dsp5680xx_target` | Freescale DSP56xx, DSP5680xx |
| **Xtensa** | `xtensa_chip_target` | Xtensa LX cores (ESP32) |
| **ESP** | `esp32_target`, `esp32s2_target`, `esp32s3_target` | ESP32 family |
| **Other** | `stm8_target`, `esirisc_target`, `quark_d20xx_target`, `quark_x10xx_target`, `ls1_sap_target`, `mem_ap_target` | STM8, eSi-RISC, Intel Quark |
| **High-Level** | `hla_target` | ST-Link, CMSIS-DAP in high-level mode |
| **Test** | `testee_target` | Testing/simulation |

**Sources:** [src/target/target.c:75-115]()

## Target Type Polymorphic Interface

The `struct target_type` defines approximately 30 function pointers that target implementations can provide. Key operation categories:

### Execution Control Methods

```mermaid
graph LR
    subgraph "Execution Control API"
        poll["poll()<br/>Check target state"]
        halt["halt()<br/>Stop execution"]
        resume["resume()<br/>Continue execution"]
        step["step()<br/>Single-step"]
        assert["assert_reset()<br/>Assert reset line"]
        deassert["deassert_reset()<br/>Release reset"]
    end
    
    poll -->|"updates"| target_state["target->state<br/>RUNNING/HALTED/RESET"]
    halt -->|"transitions to"| target_state
    resume -->|"transitions to"| target_state
```

**Sources:** [src/target/target_type.h:34-77]()

### Memory Access Methods

```mermaid
graph TB
    subgraph "Memory Access Interface"
        read_mem["read_memory()<br/>Read target memory"]
        write_mem["write_memory()<br/>Write target memory"]
        read_buf["read_buffer()<br/>Optimized reads"]
        write_buf["write_buffer()<br/>Optimized writes"]
        read_phys["read_phys_memory()<br/>Physical address"]
        write_phys["write_phys_memory()<br/>Physical address"]
        virt2phys["virt2phys()<br/>Address translation"]
    end
    
    read_buf -.default impl uses.-> read_mem
    write_buf -.default impl uses.-> write_mem
    virt2phys -->|"used by"| read_mem
    virt2phys -->|"used by"| write_mem
```

**Sources:** [src/target/target_type.h:109-145]()

### Debug Feature Methods

```mermaid
graph TB
    subgraph "Debug Features"
        add_bp["add_breakpoint()<br/>Install breakpoint"]
        remove_bp["remove_breakpoint()<br/>Remove breakpoint"]
        add_wp["add_watchpoint()<br/>Install watchpoint"]
        remove_wp["remove_watchpoint()<br/>Remove watchpoint"]
        hit_wp["hit_watchpoint()<br/>Identify hit watchpoint"]
        add_ctx["add_context_breakpoint()<br/>Context-specific BP"]
        add_hyb["add_hybrid_breakpoint()<br/>Hybrid BP"]
    end
    
    add_bp -->|"modifies"| hw_unit["Hardware Debug Unit<br/>FPB/DWT/EICE/etc"]
    add_wp -->|"modifies"| hw_unit
    hit_wp -->|"queries"| hw_unit
```

**Sources:** [src/target/target_type.h:147-174](), [src/target/breakpoints.c:40-108](), [src/target/breakpoints.c:110-157](), [src/target/breakpoints.c:159-207]()

### Target Lifecycle Methods

```mermaid
graph LR
    target_create["target_create()<br/>Allocate target instance"]
    init_target["init_target()<br/>Pre-JTAG setup"]
    examine["examine()<br/>Probe and identify"]
    deinit["deinit_target()<br/>Cleanup"]
    
    target_create --> init_target
    init_target --> examine
    examine -.called multiple times.-> examine
    deinit -.cleanup.-> target_create
```

**Sources:** [src/target/target_type.h:202-249]()

### Algorithm Execution Methods

```mermaid
graph TB
    run_alg["run_algorithm()<br/>Execute code on target"]
    start_alg["start_algorithm()<br/>Start async execution"]
    wait_alg["wait_algorithm()<br/>Wait for completion"]
    
    run_alg -->|"uses"| working_area["Working Area<br/>RAM buffer allocation"]
    start_alg -->|"uses"| working_area
    
    flash_ops["Flash Programming"]
    flash_ops -->|"uses"| run_alg
    flash_ops -->|"async"| start_alg
    flash_ops -->|"async"| wait_alg
```

**Sources:** [src/target/target_type.h:184-198]()

## ARM Target Hierarchy

ARM targets form the most extensive target family in OpenOCD. The implementation uses an inheritance-like pattern with shared base structures.

### ARM Target Family Tree

```mermaid
graph TB
    target_type["struct target_type<br/>Generic Interface"]
    
    subgraph "Base ARM Layer"
        arm_base["struct arm<br/>---<br/>Core registers<br/>CPSR/PC<br/>Core modes"]
    end
    
    subgraph "ARMv7-M Branch"
        armv7m["struct armv7m_common<br/>---<br/>Exception handling<br/>NVIC support"]
        cortexm["struct cortex_m_common<br/>---<br/>DHCSR/DCRSR/DCRDR<br/>FPB/DWT<br/>NVIC"]
        hla["hla_target<br/>High-Level Adapter"]
    end
    
    subgraph "ARMv7-A/R Branch"
        armv7a["struct armv7a_common<br/>---<br/>MMU support<br/>Cache management"]
        cortexa["struct cortex_a_common<br/>---<br/>DSCR/DRCR<br/>BVR/BCR/WVR/WCR<br/>SMP support"]
        cortexr["cortexr4_target"]
    end
    
    subgraph "ARM7/9 Branch"
        arm7_9["struct arm7_9_common<br/>---<br/>EmbeddedICE<br/>EICE watchpoints"]
        arm7["arm7tdmi_target"]
        arm9["arm9tdmi_target"]
        arm920["arm920t_target"]
        arm926["arm926ejs_target"]
        xscale["xscale_target"]
    end
    
    subgraph "ARM11 Branch"
        arm11["struct arm11_common<br/>---<br/>ITR/DTR registers<br/>ARM11 debug TAP"]
    end
    
    subgraph "ARMv8 Branch"
        aarch64["aarch64_target<br/>---<br/>64-bit registers<br/>Exception levels"]
        armv8r["armv8r_target"]
    end
    
    target_type -.implements.-> cortexm
    target_type -.implements.-> cortexa
    target_type -.implements.-> cortexr
    target_type -.implements.-> arm7
    target_type -.implements.-> arm9
    target_type -.implements.-> arm920
    target_type -.implements.-> arm926
    target_type -.implements.-> xscale
    target_type -.implements.-> arm11
    target_type -.implements.-> aarch64
    target_type -.implements.-> armv8r
    target_type -.implements.-> hla
    
    arm_base --> armv7m
    arm_base --> armv7a
    arm_base --> arm7_9
    arm_base --> arm11
    
    armv7m --> cortexm
    armv7m --> hla
    
    armv7a --> cortexa
    armv7a --> cortexr
    
    arm7_9 --> arm7
    arm7_9 --> arm9
    arm7_9 --> arm920
    arm7_9 --> arm926
    arm7_9 --> xscale
```

**Sources:** [src/target/target.c:75-115]()

### ARM Debug Interface Integration

ARM targets typically access the processor through the ARM Debug Interface (ADI v5/v6):

```mermaid
graph TB
    target_ops["Target Operations<br/>halt/resume/read/write"]
    
    target_impl["Target Implementation<br/>cortex_m/cortex_a/etc"]
    
    dap["struct adiv5_dap<br/>Debug Access Port<br/>---<br/>DP operations<br/>AP operations<br/>Transaction queue"]
    
    mem_ap["MEM-AP<br/>Memory Access Port<br/>---<br/>CSW/TAR/DRW registers"]
    
    transport["Transport Layer<br/>---<br/>adi_v5_jtag.c<br/>adi_v5_swd.c"]
    
    jtag_core["JTAG Core<br/>Command Queue"]
    
    target_ops --> target_impl
    target_impl -->|"uses"| dap
    dap -->|"queues ops"| mem_ap
    mem_ap -->|"batches"| transport
    transport --> jtag_core
```

For details on the ARM Debug Interface, see [ARM Debug Interface Architecture (ADI v5/v6)](#3.2).

**Sources:** [src/target/target.c:75-115](), [src/target/target.h:119-179]()

## Target State Management

Each target maintains a state machine that tracks execution status:

```mermaid
stateDiagram-v2
    [*] --> TARGET_UNKNOWN
    TARGET_UNKNOWN --> TARGET_RUNNING: examine()
    TARGET_UNKNOWN --> TARGET_HALTED: examine()
    
    TARGET_RUNNING --> TARGET_HALTED: halt()
    TARGET_HALTED --> TARGET_RUNNING: resume()
    TARGET_HALTED --> TARGET_DEBUG_RUNNING: run_algorithm()
    TARGET_DEBUG_RUNNING --> TARGET_HALTED: algorithm complete
    
    TARGET_RUNNING --> TARGET_RESET: assert_reset()
    TARGET_HALTED --> TARGET_RESET: assert_reset()
    TARGET_RESET --> TARGET_HALTED: deassert_reset()
    TARGET_RESET --> TARGET_RUNNING: deassert_reset()
    
    TARGET_RUNNING --> TARGET_UNAVAILABLE: power loss
    TARGET_HALTED --> TARGET_UNAVAILABLE: power loss
    TARGET_UNAVAILABLE --> TARGET_UNKNOWN: power restored
```

**States** ([src/target/target.h:55-62]()):
- `TARGET_UNKNOWN` - Initial state, not examined
- `TARGET_RUNNING` - Executing user code
- `TARGET_HALTED` - Stopped, ready for debug
- `TARGET_RESET` - Held in reset (transient)
- `TARGET_DEBUG_RUNNING` - Executing debug helper algorithm
- `TARGET_UNAVAILABLE` - Powered down or disconnected

The `poll()` method is called periodically by the server event loop to update target state.

**Sources:** [src/target/target.h:55-62]()

## Target Event System

Targets emit events at key transitions, allowing external subsystems to register callbacks:

### Event Types

```mermaid
graph TB
    subgraph "Execution Events"
        halted["TARGET_EVENT_HALTED"]
        resumed["TARGET_EVENT_RESUMED"]
        resume_start["TARGET_EVENT_RESUME_START"]
        resume_end["TARGET_EVENT_RESUME_END"]
        step_start["TARGET_EVENT_STEP_START"]
        step_end["TARGET_EVENT_STEP_END"]
    end
    
    subgraph "Reset Events"
        reset_start["TARGET_EVENT_RESET_START"]
        reset_assert["TARGET_EVENT_RESET_ASSERT"]
        reset_deassert["TARGET_EVENT_RESET_DEASSERT_POST"]
        reset_init["TARGET_EVENT_RESET_INIT"]
        reset_end["TARGET_EVENT_RESET_END"]
    end
    
    subgraph "Debug Events"
        examine_start["TARGET_EVENT_EXAMINE_START"]
        examine_end["TARGET_EVENT_EXAMINE_END"]
        debug_halted["TARGET_EVENT_DEBUG_HALTED"]
    end
    
    subgraph "GDB Events"
        gdb_attach["TARGET_EVENT_GDB_ATTACH"]
        gdb_detach["TARGET_EVENT_GDB_DETACH"]
        gdb_flash_write["TARGET_EVENT_GDB_FLASH_WRITE_START"]
        gdb_halt["TARGET_EVENT_GDB_HALT"]
    end
```

**Event Callback Registration** ([src/target/target.c:58-63]()):

```c
struct target_event_action {
	enum target_event event;
	Jim_Interp *interp;
	Jim_Obj *body;
	struct list_head list;
};
```

Callbacks are invoked via `target_call_event_callbacks()` at appropriate points in target operations.

**Sources:** [src/target/target.c:58-63](), [src/target/target.c:167-183]()

## Integration with Other Subsystems

### GDB Server Integration

The GDB server uses targets through the generic interface:

```mermaid
graph TB
    gdb["GDB Client"]
    gdb_server["gdb_server.c<br/>GDB Remote Protocol"]
    
    subgraph "Target API Usage"
        halt["target_halt()"]
        resume["target_resume()"]
        read_mem["target_read_memory()"]
        write_mem["target_write_memory()"]
        read_regs["target_get_gdb_reg_list()"]
        add_bp["target_add_breakpoint()"]
    end
    
    target["struct target"]
    
    gdb -->|"'c' continue"| gdb_server
    gdb -->|"'s' step"| gdb_server
    gdb -->|"'m' read mem"| gdb_server
    gdb -->|"'g' read regs"| gdb_server
    
    gdb_server --> halt
    gdb_server --> resume
    gdb_server --> read_mem
    gdb_server --> write_mem
    gdb_server --> read_regs
    gdb_server --> add_bp
    
    halt --> target
    resume --> target
    read_mem --> target
    write_mem --> target
    read_regs --> target
    add_bp --> target
```

**Sources:** [src/target/target.c:55-62]()

### Flash Programming Integration

Flash drivers use targets to execute programming algorithms:

```mermaid
graph LR
    flash_driver["Flash Driver<br/>stm32l4x.c"]
    
    subgraph "Target Algorithm API"
        alloc["target_alloc_working_area()<br/>Allocate RAM buffer"]
        write_buf["target_write_buffer()<br/>Write loader code"]
        run_alg["target_run_algorithm()<br/>Execute on target"]
        free["target_free_working_area()<br/>Release buffer"]
    end
    
    target["struct target"]
    
    flash_driver --> alloc
    alloc --> write_buf
    write_buf --> run_alg
    run_alg --> free
    
    alloc --> target
    write_buf --> target
    run_alg --> target
    free --> target
```

For details on flash programming, see [Flash Programming](#5).

**Sources:** [src/target/target.h:88-95]()

## Target List and Current Target

OpenOCD maintains a global linked list of all configured targets:

```c
struct target *all_targets;  // Head of linked list
```

Functions for target access:
- `get_target(const char *id)` - Find target by name or index
- `get_current_target(struct command_context *cmd_ctx)` - Get current command context target
- `get_current_target_or_null()` - Same, but returns NULL if not set

The command context maintains a `current_target` pointer that commands operate on by default. Users can switch targets with the `targets` command.

**Sources:** [src/target/target.c:117]()

## Summary

The target abstraction in OpenOCD provides:

1.  **Polymorphic Interface**: `struct target_type` enables support for 30+ CPU architectures through a common API
2.  **Execution Control**: Poll, halt, resume, step operations work across all targets
3.  **Memory Access**: Unified memory read/write with automatic buffering and optimization
4.  **Debug Features**: Hardware breakpoints, watchpoints, and context breakpoints
5.  **Algorithm Execution**: Run code on target for flash programming and other operations
6.  **Event System**: Callbacks for target state transitions
7.  **SMP Support**: Coordinate debugging across multiple cores in a cluster

This design allows the GDB server, flash programming subsystem, and command handlers to work with any supported CPU without architecture-specific code.

For implementation details:
- Target state machine, polling, and event callbacks: see [Target Management Framework](#4.1)
- ARM-specific implementations: see [ARM Architecture Support](#4.2)
- Non-ARM architectures: see [Non-ARM Target Support](#4.3)
- RTOS-aware debugging: see [RTOS Awareness](#4.4)

**Sources:** [src/target/target.c:1-183](), [src/target/target.h:1-179](), [src/target/target_type.h:1-174]()

---

