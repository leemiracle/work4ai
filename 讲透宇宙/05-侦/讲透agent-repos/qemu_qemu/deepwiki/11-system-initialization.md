<!-- source: DeepWiki mcp.deepwiki.com · repo qemu/qemu · page 11 System Initialization · fetched 2026-11-19 -->

# System Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/about/deprecated.rst](docs/about/deprecated.rst)
- [docs/about/removed-features.rst](docs/about/removed-features.rst)
- [hw/core/qdev-hotplug.c](hw/core/qdev-hotplug.c)
- [include/qapi/qmp/qerror.h](include/qapi/qmp/qerror.h)
- [qapi/block.json](qapi/block.json)
- [qapi/char.json](qapi/char.json)
- [qapi/control.json](qapi/control.json)
- [qapi/machine.json](qapi/machine.json)
- [qapi/misc.json](qapi/misc.json)
- [qapi/net.json](qapi/net.json)
- [qapi/qdev.json](qapi/qdev.json)
- [qapi/qom.json](qapi/qom.json)
- [qapi/run-state.json](qapi/run-state.json)
- [qapi/ui.json](qapi/ui.json)
- [qemu-options.hx](qemu-options.hx)
- [system/qdev-monitor.c](system/qdev-monitor.c)
- [system/vl.c](system/vl.c)

</details>



## Purpose and Scope

This page provides a high-level overview of QEMU's system initialization process. It explains the steps from the startup command-line invocation through parsing and configuration, machine and device instantiation, up to launching the main event loop that drives the virtual machine's operation.

The objective is to orient the reader to how QEMU transitions from a static command line specification of a virtual machine to running it in a real environment. For detailed operational and subsystem-specific descriptions, please refer to the linked child pages:

- [Command-Line Interface and Startup](#11.1) — Command-line option processing, machine initialization steps, main event loop, and OS abstractions.
- [Networking Stack](#11.2) — Network subsystem initialization and backends.
- [Cryptography and Security](#11.3) — Crypto libraries initialization and security features.
- [Record/Replay and Deterministic Execution](#11.4) — Setup of deterministic execution through record/replay.

Sources: [system/vl.c:1-120]()

## Initialization Overview

The core of QEMU's startup sequence is implemented in the function `qemu_init()` located in `system/vl.c`. This function processes all command-line options, configures various subsystems, creates machine instances and devices, and finally enters the main event loop.

### Initialization Phase Flow

```mermaid
flowchart TD
    main["main()"] --> qemu_init["qemu_init() (system/vl.c)"]
    qemu_init --> opts_proc["QemuOpts Processing"]
    opts_proc --> select_machine["select_machine()"]
    select_machine --> configure_accel["configure_accelerators()"]
    configure_accel --> configure_blockdev["configure_blockdev()"]
    configure_blockdev --> parse_numa["parse_numa()"]
    parse_numa --> device_init["device_init_func()"]
    device_init --> machine_done["qdev_machine_creation_done()"]
    machine_done --> mainloop["qemu_main_loop()"]

    subgraph "Subsystem Preparations"
        configure_blockdev
        parse_numa
    end
```
Sources: [system/vl.c:1-200]()

## Command-Line Option Processing

QEMU handles command-line options using the `QemuOpts` framework alongside modern QAPI-based configuration for more complex objects. The option definitions reside in `qemu-options.hx`, employing the `DEF()` macro to generate code and help text.

Key command-line flags and their purposes include:

| Option | Flag(s) | Description |
|--------|---------|-------------|
| `-machine` | `QEMU_OPTION_machine` | Selects machine type and associated properties (e.g., accelerators like kvm, tcg) [qemu-options.hx:27-52]() |
| `-help` | `-h`, `-help` | Display help and exit [qemu-options.hx:13-18]() |
| `-version` | `-version` | Display version information and exit [qemu-options.hx:20-25]() |

The option data is stored temporarily in specialized data structures during parsing, such as `machine_opts_dict` (a `QDict`), linked lists for device and object options, and queues for block device options [system/vl.c:150-185]().

### Configuration Storage Data Structures

```mermaid
graph TB
    subgraph "Configuration Storage"
        MachineOptsDict["machine_opts_dict (QDict)"]
        ObjectOptions["object_opts (QTAILQ of ObjectOption)"]
        DeviceOptions["device_opts (QTAILQ of DeviceOption)"]
        BlockdevQueue["bdo_queue (BlockdevOptionsQueue)"]
    end

    subgraph "Static Parser Variables"
        cpu_option["cpu_option (const char*)"]
        mem_path["mem_path (const char*)"]
        incoming["incoming (const char*)"]
        accelerators["accelerators (const char*)"]
    end

    Parser["qemu_init() Command-Line Parser"] --> MachineOptsDict
    Parser --> ObjectOptions
    Parser --> DeviceOptions
    Parser --> BlockdevQueue
    Parser --> cpu_option
    Parser --> mem_path
    Parser --> incoming
    Parser --> accelerators
```
Sources: [system/vl.c:168-185](), [qemu-options.hx:13-73]()

## Event Loop Initialization

QEMU's runtime operates around a central event loop based on the `AioContext` structure managing asynchronous events and I/O.

### Key Components of the Event Loop

| Component | Code Entity | Description |
|-----------|-------------|-------------|
| **AioContext** | `AioContext` (struct) in `util/async.c` | Main container for managing event sources such as file descriptors, timers, and bottom halves [util/async.c:70-120]() |
| **Bottom Half (BH)** | `QEMUBH` | Lightweight deferred callbacks executed shortly after their trigger [util/async.c:60-75]() |
| **Timers** | `QEMUTimer` | Timers triggered at specific clock deadlines, coordinated by `main_loop_tlg` [include/qemu/timer.h:85-95]() |
| **IOThread** | `IOThread` | Threads each with own `AioContext` used for offloading I/O workloads [system/iothread.c:28-65]() |

Sources: [util/async.c:60-120](), [include/qemu/timer.h:85-95]()

### Timer System Setup

The main loop timer list group `main_loop_tlg` holds timers grouped by clock domains including realtime and virtual clocks. This grouping enables layered timing control for guest execution [include/qemu/timer.h:90-100]().

Sources: [include/qemu/timer.h:90-100]()

## Machine and Device Initialization

Once command-line options are parsed and validated, QEMU instantiates the selected machine platform and emulates PCs, SoCs or others as appropriate.

- The `-machine` option (with properties such as `accel=kvm`) controls platform type and hardware acceleration backend [qemu-options.hx:27-76]().
- Default devices like VGA, serial ports, floppy controllers are automatically added unless disabled via explicit command-line flags or options [system/vl.c:198-210]().

### Default Device Creation Logic

```mermaid
graph LR
    UCmdLine["User Command Line"]
    FlagsCheck["Check default_device flags"]
    DefaultDeviceSet["default_list array in system/vl.c"]
    CreateDevice["Create Device"]

    UCmdLine --> FlagsCheck
    FlagsCheck --> DefaultDeviceSet
    DefaultDeviceSet --> CreateDevice
```
Sources: [system/vl.c:198-210](), [qemu-options.hx:27-76]()

## Subsystem Overviews

The system initialization incorporates setup and preparation of multiple subsystems critical for full VM operation. These are explored comprehensively in linked child pages:

- **Command-Line Interface and Startup** (#11.1): Describes command-line option handling, processing `QemuOpts`, machine initialization calls, main event loop startup, and platform-specific abstractions.  
- **Networking Stack** (#11.2): Covers net backend initialization including tap, slirp, vhost-user, vDPA, socket handling, filters, and COLO networking.  
- **Cryptography and Security** (#11.3): Details crypto library initialization (ciphers, hashes, TLS), key management, authz framework, and confidential computing facilities like SEV and SGX.  
- **Record/Replay and Deterministic Execution** (#11.4): Explains deterministic execution infrastructure, capturing and replaying I/O, interrupts, and timers for replay accuracy.

Sources: [system/vl.c:1-300]()

## Transition to Runtime/Main Loop

After complete startup, QEMU transitions into runtime by entering the main event loop which continuously polls async file descriptors, runs pending timers, and executes bottom halves.

- `aio_poll()` checks and handles pending I/O events [util/aio-posix.c:37-40]().  
- `qemu_clock_run_all_timers()` processes expired timers for all clock domains [include/qemu/timer.h:230-237]().  
- `aio_bh_poll()` runs bottom half callbacks to handle deferred events [util/async.c:181-228]().  

This event-driven loop drives emulated device operation, guest CPU execution, and host-guest interactions continuously [system/vl.c:1-1000]().

Sources: [system/vl.c:1-1000](), [util/async.c:181-228](), [include/qemu/timer.h:230-237]()

---

# References and Sources

- [system/vl.c:1-300]()  
- [qemu-options.hx:1-100]()  
- [util/async.c:1-228]()  
- [system/iothread.c:1-100]()  
- [include/qemu/main-loop.h:1-100]()  
- [include/qemu/timer.h:48-100,230-237]()  
- [util/aio-posix.c:37-40]()

---

