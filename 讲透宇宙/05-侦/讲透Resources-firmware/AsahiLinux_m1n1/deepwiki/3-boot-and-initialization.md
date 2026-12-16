<!-- source: DeepWiki mcp.deepwiki.com · repo AsahiLinux/m1n1 · page 3 Boot and Initialization · fetched 2026-11-16 -->

# Boot and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [m1n1-raw.ld](m1n1-raw.ld)
- [m1n1.conf.example](m1n1.conf.example)
- [m1n1.ld](m1n1.ld)
- [src/dlmalloc/malloc_config.h](src/dlmalloc/malloc_config.h)
- [src/heapblock.c](src/heapblock.c)
- [src/kboot.c](src/kboot.c)
- [src/libfdt/libfdt_env.h](src/libfdt/libfdt_env.h)
- [src/main.c](src/main.c)
- [src/midr.h](src/midr.h)
- [src/mitigations.c](src/mitigations.c)
- [src/mitigations.h](src/mitigations.h)
- [src/smp.c](src/smp.c)
- [src/smp.h](src/smp.h)
- [src/soc.h](src/soc.h)
- [src/start.S](src/start.S)
- [src/startup.c](src/startup.c)
- [sysinc/assert.h](sysinc/assert.h)
- [sysinc/errno.h](sysinc/errno.h)
- [tools/kmutil.sh](tools/kmutil.sh)

</details>



The boot and initialization process in m1n1 encompasses all operations from the initial hardware entry point through system setup and the decision-making logic that determines whether to enter proxy mode or execute a payload.

For detailed information on specific topics, see the following child pages:
- **[Boot Entry Point and Main Flow](#3.1)**: Details on the assembly entry, relocation, and the `m1n1_main()` C entry point.
- **[Apple Device Tree (ADT) System](#3.2)**: Explains how m1n1 parses the hardware description provided by iBoot.
- **[Device Tree Configuration (kboot)](#3.3)**: Documentation on how m1n1 prepares the Flattened Device Tree (FDT) for the Linux kernel.
- **[CPU and Hardware Initialization](#3.4)**: Coverage of CPU-specific "chicken bits," errata, and SMP startup.

## Boot Flow Overview

The boot process follows a sequence from firmware handover to either payload execution or the interactive proxy mode.

```mermaid
sequenceDiagram
    participant Boot as "iBoot/Firmware"
    participant Entry as "Assembly Entry (_start)"
    participant StartupC as "C Startup (_start_c)"
    participant Main as "m1n1_main()"
    participant Init as "Initialization"
    participant Actions as "run_actions()"
    participant Next as "Next Stage"
    
    Boot->>Entry: Entry at EL2/EL3
    Entry->>Entry: apply_rela (Relocation)
    Entry->>StartupC: Branch to C
    StartupC->>StartupC: BSS clear, UART init
    StartupC->>Main: Call m1n1_main
    
    Main->>Init: firmware_init()
    Main->>Init: heapblock_init()
    Main->>Init: mmu_init()
    Main->>Init: aic_init()
    Main->>Init: pmgr_init()
    Main->>Init: display_init()
    
    Main->>Actions: run_actions()
    
    alt Payload Found
        Actions->>Next: payload_run()
        Next->>Next: kboot sequence
        Next->>Next: Vector to kernel
    else No Payload
        Actions->>Actions: uartproxy_run()
        Note over Actions: Interactive Proxy Mode
    end
```
Sources: [src/start.S:65-108](), [src/startup.c:162-216](), [src/main.c:142-213]()

## Initialization Phases

The initialization in `m1n1_main` [src/main.c:142-213]() proceeds through several distinct phases:

### Core Initialization
| Function | Purpose | Details |
|----------|---------|---------|
| `firmware_init()` | Detect firmware | Detects firmware environment [src/main.c:150](). |
| `heapblock_init()`| Boot allocator | Sets up `heap_base` for memory management [src/main.c:152](). |
| `mmu_init()` | Virtual Memory | Sets up page tables and enables the MMU [src/main.c:158](). |
| `aic_init()` | Interrupts | Initializes the Apple Interrupt Controller [src/main.c:159](). |

### Hardware Subsystems
| Function | Purpose | Details |
|----------|---------|---------|
| `wdt_disable()` | Watchdog | Prevents resets during debugging [src/main.c:161](). |
| `pmgr_init()` | Power/Clocks | Initializes power domains and clock control [src/main.c:163](). |
| `display_init()`| Display | Setup DCP and display hardware [src/main.c:168](). |
| `sep_init()` | Secure Enclave | Initialize SEP for random number generation [src/main.c:183](). |

Sources: [src/main.c:142-186]()

## Control Flow Decisions

After initialization, `run_actions()` [src/main.c:72-140]() determines the execution path. This logic bridges the high-level boot strategy to specific code entities.

```mermaid
graph TD
    subgraph "Logic Space"
        START["run_actions()"]
        TIMEOUT{"Early Proxy Timeout?"}
        PAYLOAD_CHECK{"Payload Found?"}
    end

    subgraph "Code Entity Space"
        USB_INIT["usb_init()"]
        USB_VUART["usb_iodev_vuart_setup()"]
        P_RUN["payload_run()"]
        UP_RUN["uartproxy_run()"]
    end

    START --> TIMEOUT
    TIMEOUT -- "Yes" --> USB_INIT
    USB_INIT --> USB_VUART
    USB_VUART --> UP_RUN
    
    TIMEOUT -- "No/Timeout" --> PAYLOAD_CHECK
    PAYLOAD_CHECK -- "Yes" --> P_RUN
    PAYLOAD_CHECK -- "No" --> UP_RUN
```
Sources: [src/main.c:72-140](), [src/payload.c:1-20]()

## SMP and Secondary Cores

m1n1 handles multi-core startup by managing secondary CPUs through a spin table mechanism.

| Entity | Role |
|--------|------|
| `smp_start_secondaries()` | Scans ADT `/cpus` and powers on cores [src/smp.c:230-320](). |
| `spin_table` | Communication structure for secondary core tasks [src/smp.c:30-36](). |
| `smp_secondary_entry()` | Loop where secondary cores wait for `target` function pointers [src/smp.c:60-106](). |
| `secondary_stacks` | Per-CPU stacks allocated during SMP bringup [src/smp.c:45-46](). |

Sources: [src/smp.c:60-106](), [src/smp.c:230-320](), [src/smp.h:9-14]()

## Transition to Next Stage

When a payload (like a Linux kernel) is ready to boot, m1n1 prepares the environment and transfers control via the `next_stage` structure [src/main.c:34]().

1.  **FDT Configuration**: `kboot` modifies the Flattened Device Tree, setting properties like `kaslr-seed` and `rng-seed` using data from SEP or ADT [src/kboot.c:108-178]().
2.  **Subsystem Shutdown**: Peripherals are put into a safe state (e.g., `nvme_shutdown()`, `mmu_shutdown()`) [src/main.c:196-205]().
3.  **Vectoring**: The CPU branches to `next_stage.entry` [src/main.c:209-210]().

```mermaid
graph LR
    subgraph "Transition Logic"
        KBOOT["kboot.c"]
        SHUTDOWN["m1n1_main() shutdown sequence"]
        VECTOR["Vector to next stage"]
    end

    subgraph "Target Entities"
        FDT["libfdt/fdt_setprop"]
        MMU_OFF["mmu_shutdown()"]
        ENTRY["next_stage.entry()"]
    end

    KBOOT --> FDT
    SHUTDOWN --> MMU_OFF
    MMU_OFF --> VECTOR
    VECTOR --> ENTRY
```
Sources: [src/main.c:190-213](), [src/kboot.c:108-178](), [src/kboot.c:180-230]()

## Boot Arguments

The `boot_args` structure [src/startup.c:16]() is passed from iBoot and contains critical physical and virtual memory addresses.

*   **`virt_base` / `phys_base`**: Used to calculate offsets for the ADT and other firmware-provided buffers [src/startup.c:74-75]().
*   **`top_of_kernel_data`**: Defines the start of the m1n1 heap [src/heapblock.c:20-28]().
*   **`video`**: Contains framebuffer base address, stride, width, and height [src/startup.c:78-85]().

Sources: [src/startup.c:66-159](), [src/xnuboot.h:1-32]()

---

