<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · extra page Kernel Support, Bootloaders and Workloads · fetched 2026-11-19 -->

# Kernel Support, Bootloaders and Workloads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/example/arm/baremetal.py](configs/example/arm/baremetal.py)
- [configs/example/arm/devices.py](configs/example/arm/devices.py)
- [configs/example/arm/dist_bigLITTLE.py](configs/example/arm/dist_bigLITTLE.py)
- [configs/example/arm/fs_bigLITTLE.py](configs/example/arm/fs_bigLITTLE.py)
- [configs/example/arm/fs_power.py](configs/example/arm/fs_power.py)
- [configs/example/arm/ruby_fs.py](configs/example/arm/ruby_fs.py)
- [configs/example/arm/starter_fs.py](configs/example/arm/starter_fs.py)
- [configs/example/arm/starter_se.py](configs/example/arm/starter_se.py)
- [configs/example/arm/workloads.py](configs/example/arm/workloads.py)
- [src/arch/arm/ArmFsWorkload.py](src/arch/arm/ArmFsWorkload.py)
- [src/arch/arm/freebsd/fs_workload.cc](src/arch/arm/freebsd/fs_workload.cc)
- [src/arch/arm/freebsd/fs_workload.hh](src/arch/arm/freebsd/fs_workload.hh)
- [src/arch/arm/linux/fs_workload.cc](src/arch/arm/linux/fs_workload.cc)
- [src/arch/arm/linux/fs_workload.hh](src/arch/arm/linux/fs_workload.hh)
- [src/arch/generic/freebsd/threadinfo.hh](src/arch/generic/freebsd/threadinfo.hh)
- [src/arch/generic/linux/threadinfo.hh](src/arch/generic/linux/threadinfo.hh)
- [src/arch/mips/linux/hwrpb.hh](src/arch/mips/linux/hwrpb.hh)
- [src/arch/mips/linux/thread_info.hh](src/arch/mips/linux/thread_info.hh)
- [src/base/Graphics.py](src/base/Graphics.py)
- [src/base/bmpwriter.cc](src/base/bmpwriter.cc)
- [src/base/bmpwriter.hh](src/base/bmpwriter.hh)
- [src/base/imgwriter.cc](src/base/imgwriter.cc)
- [src/base/imgwriter.hh](src/base/imgwriter.hh)
- [src/base/pngwriter.cc](src/base/pngwriter.cc)
- [src/base/pngwriter.hh](src/base/pngwriter.hh)
- [src/base/socket.cc](src/base/socket.cc)
- [src/base/socket.hh](src/base/socket.hh)
- [src/base/socket.test.cc](src/base/socket.test.cc)
- [src/base/vnc/Vnc.py](src/base/vnc/Vnc.py)
- [src/base/vnc/vncinput.cc](src/base/vnc/vncinput.cc)
- [src/base/vnc/vncinput.hh](src/base/vnc/vncinput.hh)
- [src/base/vnc/vncserver.cc](src/base/vnc/vncserver.cc)
- [src/base/vnc/vncserver.hh](src/base/vnc/vncserver.hh)
- [src/dev/serial/Terminal.py](src/dev/serial/Terminal.py)
- [src/dev/serial/terminal.cc](src/dev/serial/terminal.cc)
- [src/dev/serial/terminal.hh](src/dev/serial/terminal.hh)
- [src/kern/freebsd/events.cc](src/kern/freebsd/events.cc)
- [src/kern/freebsd/events.hh](src/kern/freebsd/events.hh)
- [src/kern/linux/events.cc](src/kern/linux/events.cc)
- [src/kern/linux/events.hh](src/kern/linux/events.hh)
- [src/kern/linux/helpers.cc](src/kern/linux/helpers.cc)
- [src/kern/linux/helpers.hh](src/kern/linux/helpers.hh)
- [src/kern/linux/printk.cc](src/kern/linux/printk.cc)
- [src/kern/linux/printk.hh](src/kern/linux/printk.hh)
- [src/kern/system_events.cc](src/kern/system_events.cc)
- [src/kern/system_events.hh](src/kern/system_events.hh)
- [src/mem/SharedMemoryServer.py](src/mem/SharedMemoryServer.py)
- [src/mem/shared_memory_server.cc](src/mem/shared_memory_server.cc)
- [src/mem/shared_memory_server.hh](src/mem/shared_memory_server.hh)
- [system/arm/bootloader/arm64/boot.S](system/arm/bootloader/arm64/boot.S)
- [system/arm/bootloader/arm64/makefile](system/arm/bootloader/arm64/makefile)

</details>



This page details how gem5 supports operating system kernels, specifically focusing on Linux and FreeBSD. It covers the helper code for kernel interactions, the `printk` and event mechanisms, the `KernelWorkload` and `FsWorkload` classes, ARM bootloaders and device trees, and the host interfaces for terminal and VNC.

## OS Kernel Support Code

gem5 provides specific helper code to interact with guest operating systems, primarily Linux and FreeBSD. This code facilitates debugging and understanding kernel behavior within the simulation.

### Linux Kernel Helpers

The `src/kern/linux/helpers.cc` file contains functions to interact with the Linux kernel. A notable example is the `dumpDmesg` function, which reads and prints the kernel's dmesg ring buffer. This is crucial for debugging kernel panics or oopses.

The `dumpDmesg` function works by:
1.  Retrieving the guest byte order and symbol table from the `ThreadContext` and `System` objects [src/kern/linux/helpers.cc:133-135]().
2.  Locating key kernel symbols like `__log_buf`, `log_buf_len`, `log_first_idx`, and `log_next_idx` in the kernel's symbol table [src/kern/linux/helpers.cc:136-142]().
3.  Reading the values of these symbols using a `TranslatingPortProxy` to access guest memory [src/kern/linux/helpers.cc:151-153]().
4.  Normalizing and reading the dmesg ring buffer content into a local buffer, handling cases where the buffer wraps around [src/kern/linux/helpers.cc:161-181]().
5.  Iterating through the buffer and calling `dumpDmesgEntry` for each entry to format and print the dmesg messages [src/kern/linux/helpers.cc:184-190]().

The structure of a dmesg entry for Linux versions prior to v5.10 is defined by the `DmesgEntry` struct [src/kern/linux/helpers.cc:81-90]().

#### Thread Information

The `src/arch/generic/linux/threadinfo.hh` header defines the `ThreadInfo` class, which provides methods to extract information about the currently executing thread/process from the Linux kernel's `task_struct`. This includes the process ID (PID), thread group ID (TGID), start time, and command name.

The `ThreadInfo` class uses kernel symbols like `thread_info_task`, `task_struct_pid`, `task_struct_tgid`, `task_struct_start_time`, and `task_struct_comm` to read relevant data from the guest memory [src/arch/generic/linux/threadinfo.hh:90-167]().

### FreeBSD Kernel Helpers

Similar helper functions exist for FreeBSD in `src/kern/freebsd/`.

### Printk and Events

gem5 intercepts `printk` messages from the Linux kernel and `printf` messages from the FreeBSD kernel. These messages are typically printed to the gem5 console, aiding in debugging the guest OS.

The `src/kern/linux/printk.cc` file contains the implementation for handling Linux `printk` messages.

Kernel events are handled by classes like `PanicOrOopsEvent` [src/kern/linux/events.hh]() and `UDelayEvent` [src/kern/linux/events.hh]().
-   `PanicOrOopsEvent` is triggered when the kernel panics or oopses. It can be configured to dump the dmesg buffer and then either continue, exit the simulation, or panic gem5 [src/kern/linux/events.cc:61-77]().
-   `UDelayEvent` is used to skip `__delay` and `__loop_delay` functions in the ARM full-system simulation, effectively quiescing the CPU for a specified duration [src/kern/linux/events.cc:81-95]().

#### Kernel Event Handling Flow
```mermaid
graph TD
    A[Guest OS Kernel] -->|printk/oops/panic| B{gem5 Kernel Event Handler}
    B --> C{Event Type?}
    C -- "Panic/Oops" --> D[PanicOrOopsEvent]
    D --> E[Dump dmesg buffer]
    E --> F{Configured Behavior?}
    F -- "Continue" --> G[Simulation Continues]
    F -- "DumpDmesgAndExit" --> H[Exit Simulation]
    F -- "DumpDmesgAndPanic" --> I[gem5 Panic]
    C -- "Delay" --> J[UDelayEvent]
    J --> K[Quiesce CPU for duration]
    K --> G
```
Sources:
- `src/kern/linux/helpers.cc`
- `src/arch/generic/linux/threadinfo.hh`
- `src/kern/linux/events.cc`
- `src/kern/linux/events.hh`
- `src/kern/linux/printk.cc`
- `src/kern/freebsd/events.cc`
- `src/kern/freebsd/events.hh`

## KernelWorkload and FsWorkload

gem5 uses `KernelWorkload` and `FsWorkload` classes to manage the guest OS kernel and its associated files in full-system simulations.

-   `KernelWorkload` (e.g., `ArmFsLinux` [configs/example/arm/fs_bigLITTLE.py:150]()) is a base class for OS-specific workloads. It typically holds information about the kernel image, command line arguments, and device tree blob (DTB).
-   `FsWorkload` (e.g., `src/arch/arm/linux/fs_workload.hh`, `src/arch/arm/freebsd/fs_workload.hh`) is the architecture-specific implementation that handles loading the kernel and setting up the initial execution environment.

For ARM Linux, the `ArmFsLinux` workload is used [configs/example/arm/fs_bigLITTLE.py:150](). It takes the kernel object file and can be configured with a boot script [configs/example/arm/fs_bigLITTLE.py:151](). The `command_line` attribute is used to pass boot arguments to the kernel [configs/example/arm/starter_fs.py:182]().

### Workload Configuration Example (ARM Linux)
```python
# configs/example/arm/fs_bigLITTLE.py
sys = devices.SimpleSystem(
    caches,
    mem_size,
    platform(),
    workload=ArmFsLinux(object_file=SysPaths.binary(kernel)),
    readfile=bootscript,
)
```
This snippet shows how an `ArmFsLinux` workload is instantiated with a kernel binary and a boot script.

Sources:
- `configs/example/arm/fs_bigLITTLE.py`
- `configs/example/arm/starter_fs.py`
- `src/arch/arm/linux/fs_workload.cc`
- `src/arch/arm/linux/fs_workload.hh`
- `src/arch/arm/freebsd/fs_workload.cc`
- `src/arch/arm/freebsd/fs_workload.hh`
- `configs/example/arm/workloads.py`
- `src/arch/arm/ArmFsWorkload.py`

## ARM Bootloaders and Device Trees

In ARM full-system simulations, gem5 often uses a small bootloader to initialize the system and jump to the kernel. Device trees are crucial for the kernel to discover and configure hardware components.

### ARM Bootloaders

gem5 provides a minimal ARM bootloader, typically written in assembly, to perform initial system setup before handing control to the operating system kernel. For AArch64, the bootloader code is found in `system/arm/bootloader/arm64/boot.S`.

The bootloader's responsibilities include:
-   Saving important values passed by gem5, such as the Device Tree Blob (DTB) address, kernel entry point, and CPU release address [system/arm/bootloader/arm64/boot.S:44-49]().
-   Performing initial EL3 (Exception Level 3) initialization, setting up SCR_EL3 and CPTR_EL3 registers [system/arm/bootloader/arm64/boot.S:54-69]().
-   Configuring the Generic Interrupt Controller (GIC), including enabling interrupt groups and setting up redistributors for GICv3 [system/arm/bootloader/arm64/boot.S:81-150]().
-   Preparing the switch to EL2_SP1 mode from EL3 [system/arm/bootloader/arm64/boot.S:155-161]().
-   Setting up kernel parameters (x0-x3 registers) [system/arm/bootloader/arm64/boot.S:166-169]().

The `setupBootLoader` method of the platform (e.g., `sys.realview.setupBootLoader` [configs/example/arm/fs_bigLITTLE.py:176]()) is responsible for loading this bootloader into memory and configuring the system to start execution from it.

### Device Trees

Device Tree Blobs (DTBs) are used by the Linux kernel to describe the hardware configuration of the system. In gem5, DTBs can be explicitly provided via command-line arguments (e.g., `--dtb` [configs/example/arm/fs_bigLITTLE.py:204]()) or automatically generated by gem5.

If no DTB is specified, gem5 can generate one based on the simulated hardware configuration [configs/example/arm/starter_fs.py:158-161](). The generated DTB is then passed to the kernel.

The kernel command line also includes parameters like `console=ttyAMA0`, `root=/dev/vda1`, and `mem=<mem_size>` to inform the kernel about the console device, root filesystem, and memory size [configs/example/arm/starter_fs.py:168-181]().

#### ARM Boot Process Diagram
```mermaid
graph TD
    A[gem5 Simulation Start] --> B[Platform Initialization]
    B --> C[Load ARM Bootloader]
    C --> D[Bootloader Execution (boot.S)]
    D --> E[Save DTB Address, Kernel Entry Point]
    D --> F[Initialize EL3, GIC]
    D --> G[Switch to EL2_SP1]
    G --> H[Set Kernel Parameters (x0-x3)]
    H --> I[Jump to Kernel Entry Point]
    I --> J[Linux Kernel Boot]
    J --> K[Parse Device Tree Blob (DTB)]
    K --> L[Discover and Configure Hardware]
    L --> M[Mount Root Filesystem]
    M --> N[OS Running]

    subgraph gem5
        B
        C
    end

    subgraph ARM Bootloader
        D
        E
        F
        G
        H
        I
    end

    subgraph Linux Kernel
        J
        K
        L
        M
        N
    end
```
Sources:
- `system/arm/bootloader/arm64/boot.S`
- `configs/example/arm/fs_bigLITTLE.py`
- `configs/example/arm/starter_fs.py`

## Terminal and VNC Host Interfaces

gem5 provides interfaces to interact with the simulated system's console and graphical output from the host machine.

### Terminal Interface

The `src/dev/serial/terminal.cc` and `src/dev/serial/Terminal.py` files implement the terminal device. This allows the guest OS's console output to be redirected to the host's standard output or a specified file, and for input to be provided to the guest.

The `Terminal` SimObject [src/dev/serial/Terminal.py]() connects to a `SerialPort` on the simulated system. It can be configured to listen on a specific port or file descriptor.

### VNC Host Interface

The `src/base/vnc/vncserver.cc` and `src/base/vnc/Vnc.py` files implement a VNC server within gem5. This allows a standard VNC client to connect to the simulation and view the graphical output of the guest OS, as well as provide input (keyboard/mouse).

The `VncServer` class [src/base/vnc/vncserver.cc:118]() extends `VncInput` [src/base/vnc/vncserver.cc:118]() and manages the VNC protocol.
-   It listens for incoming VNC client connections on a specified port [src/base/vnc/vncserver.cc:120]().
-   When a client connects, it handles the VNC protocol handshake, including protocol version negotiation, security authentication, and client initialization [src/base/vnc/vncserver.cc:218-223]().
-   It uses `ListenEvent` and `DataEvent` to handle asynchronous socket events [src/base/vnc/vncserver.cc:87-113]().
-   The `pixelConverter` static member defines the pixel format used for rendering [src/base/vnc/vncserver.cc:74-78]().

#### VNC Server Connection Flow
```mermaid
graph TD
    A[VNC Client] -->|Connect to Port| B[VncServer::listen()]
    B --> C[ListenSocket::accept()]
    C --> D[VncServer::accept()]
    D --> E[Send VNC Protocol Version]
    E --> F[Receive Client Protocol Version]
    F --> G[Perform Security Handshake]
    G --> H[Receive ClientInit Message]
    H --> I[VNC Client Attached]
    I --> J[VNC Server Sends Framebuffer Updates]
    J --> K[VNC Server Receives Input Events]
```
Sources:
- `src/dev/serial/terminal.cc`
- `src/dev/serial/Terminal.py`
- `src/base/vnc/vncserver.cc`
- `src/base/vnc/vncserver.hh`
- `src/base/vnc/Vnc.py`
- `src/base/socket.cc`
- `src/base/socket.hh`
- `src/base/vnc/vncinput.hh`
- `src/base/vnc/vncinput.cc`

---

