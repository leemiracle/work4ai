<!-- source: DeepWiki mcp.deepwiki.com · repo espressif/qemu · page 8 User-Mode Emulation · fetched 2026-11-24 -->

# User-Mode Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bsd-user/bsd-file.h](bsd-user/bsd-file.h)
- [bsd-user/bsd-mem.h](bsd-user/bsd-mem.h)
- [bsd-user/bsdload.c](bsd-user/bsdload.c)
- [bsd-user/elfload.c](bsd-user/elfload.c)
- [bsd-user/freebsd/os-misc.h](bsd-user/freebsd/os-misc.h)
- [bsd-user/freebsd/os-proc.c](bsd-user/freebsd/os-proc.c)
- [bsd-user/freebsd/os-proc.h](bsd-user/freebsd/os-proc.h)
- [bsd-user/freebsd/os-stat.h](bsd-user/freebsd/os-stat.h)
- [bsd-user/freebsd/os-syscall.c](bsd-user/freebsd/os-syscall.c)
- [bsd-user/main.c](bsd-user/main.c)
- [bsd-user/mmap.c](bsd-user/mmap.c)
- [bsd-user/qemu.h](bsd-user/qemu.h)
- [bsd-user/signal-common.h](bsd-user/signal-common.h)
- [bsd-user/signal.c](bsd-user/signal.c)
- [bsd-user/syscall_defs.h](bsd-user/syscall_defs.h)
- [bsd-user/uaccess.c](bsd-user/uaccess.c)
- [include/qemu/log.h](include/qemu/log.h)
- [include/user/abitypes.h](include/user/abitypes.h)
- [include/user/thunk.h](include/user/thunk.h)
- [linux-user/elfload.c](linux-user/elfload.c)
- [linux-user/ioctls.h](linux-user/ioctls.h)
- [linux-user/linux_loop.h](linux-user/linux_loop.h)
- [linux-user/main.c](linux-user/main.c)
- [linux-user/mmap.c](linux-user/mmap.c)
- [linux-user/qemu.h](linux-user/qemu.h)
- [linux-user/signal-common.h](linux-user/signal-common.h)
- [linux-user/signal.c](linux-user/signal.c)
- [linux-user/strace.c](linux-user/strace.c)
- [linux-user/strace.list](linux-user/strace.list)
- [linux-user/syscall.c](linux-user/syscall.c)
- [linux-user/syscall_defs.h](linux-user/syscall_defs.h)
- [linux-user/syscall_types.h](linux-user/syscall_types.h)
- [linux-user/thunk.c](linux-user/thunk.c)
- [linux-user/trace-events](linux-user/trace-events)
- [linux-user/uaccess.c](linux-user/uaccess.c)
- [linux-user/user-mmap.h](linux-user/user-mmap.h)
- [tests/unit/test-logging.c](tests/unit/test-logging.c)
- [util/log.c](util/log.c)

</details>



User-mode emulation allows QEMU to run single binaries compiled for a different "guest" architecture (e.g., Xtensa or RISC-V) directly on a "host" operating system (e.g., x86_64 Linux). Unlike full-system emulation, which simulates an entire hardware SoC and its peripherals, user-mode emulation only simulates the CPU and intercepts system calls to translate them into host-native operations.

This mode is divided into two primary implementations:
*   **linux-user**: Emulates the Linux kernel ABI for foreign binaries. [linux-user/main.c:1-18]().
*   **bsd-user**: Emulates BSD (FreeBSD, NetBSD, OpenBSD) kernel ABIs. [bsd-user/main.c:1-19]().

### Architectural Overview

The user-mode engine functions by loading a guest executable into the host's virtual address space, initializing a `TaskState` structure to track per-thread guest context, and entering an execution loop. When the guest CPU executes a supervisor call (syscall) instruction, QEMU intercepts the exception and dispatches it to a translation layer.

#### Code-to-System Mapping

The following diagram maps high-level user-mode concepts to their primary implementation entities in the codebase.

| System Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Process State** | `TaskState` | Holds per-thread metadata, signal masks, and TID. [linux-user/qemu.h:98-165]() |
| **Binary Metadata** | `image_info` | Tracks guest load addresses, stack location, and ELF flags. [linux-user/qemu.h:24-69]() |
| **Execution Loop** | `cpu_loop()` | Architecture-specific loop that handles traps and syscalls. [linux-user/main.c:234-245]() |
| **Syscall Entry** | `do_syscall()` | The central dispatcher for guest-to-host syscall translation. [linux-user/syscall.c:13200-13250]() |

```mermaid
graph TD
    subgraph "Code Entity Space"
        MAIN["linux-user/main.c: main()"]
        LOADER["linux-user/elfload.c: load_elf_binary()"]
        LOOP["linux-user/main.c: cpu_loop()"]
        DISPATCH["linux-user/syscall.c: do_syscall()"]
        TS["struct TaskState"]
        IMG["struct image_info"]
    end

    subgraph "Execution Flow"
        START["Start QEMU User"] --> PARSE["Parse ELF Header"]
        PARSE --> ALLOC["Reserve Guest VA Space"]
        ALLOC --> INIT_TS["Initialize TaskState"]
        INIT_TS --> JUMP["Jump to Guest Entry"]
        JUMP --> SYSCALL["Guest Syscall Instruction"]
        SYSCALL --> TRAP["CPU Trap / Exception"]
        TRAP --> DISPATCH
    end

    MAIN -- "instantiates" --> IMG
    LOADER -- "populates" --> IMG
    MAIN -- "starts" --> LOOP
    LOOP -- "calls" --> DISPATCH
    DISPATCH -- "reads/updates" --> TS
```
Sources: [linux-user/main.c:143-232](), [linux-user/qemu.h:98-165](), [linux-user/elfload.c:1-29]()

---

### Linux-User: Syscall and Signal Management

The `linux-user` implementation is the most mature, supporting a wide array of architectures. It handles the translation of data structures (thunking) between guest and host, as guest and host may have different endianness, word sizes, or structure alignments.

*   **Syscall Dispatch**: The `do_syscall()` function in `linux-user/syscall.c` acts as the primary switchboard. [linux-user/syscall.c:13200-13250]().
*   **Memory Management**: It manages guest memory using `target_mmap` and `target_mprotect`, ensuring the guest's view of memory does not conflict with QEMU's own memory usage. [linux-user/mmap.c:167-180]().
*   **Signal Handling**: Guest signals are intercepted by host signal handlers (`host_signal_handler`) and queued for delivery to the guest via `process_pending_signals()`. [linux-user/signal.c:44-60]().

For detailed technical documentation on thunking, signal frames, and the syscall dispatcher, see **[Linux-User: Syscall Translation and Signal Handling](#8.1)**.

Sources: [linux-user/syscall.c:1-145](), [linux-user/signal.c:178-200](), [linux-user/mmap.c:37-55]()

---

### Binary Loading and BSD-User

Before execution begins, QEMU must load the guest binary into memory. This involves parsing the ELF headers, mapping segments, and setting up the stack and auxiliary vector (`auxv`).

*   **ELF Loading**: The loader parses the ELF file and handles the interpreter (dynamic linker) if the binary is dynamically linked. [linux-user/elfload.c:1-29]().
*   **Address Space**: QEMU uses `reserved_va` to ensure that 32-bit guests running on 64-bit hosts have a contiguous block of memory. [linux-user/main.c:110-123]().
*   **BSD Support**: While similar to Linux-user, `bsd-user` provides specific syscall shims for FreeBSD, NetBSD, and OpenBSD. [bsd-user/freebsd/os-syscall.c:217-235]().

For details on the ELF loading process, TaskState initialization, and BSD-specific implementations, see **[ELF Binary Loading and BSD-User](#8.2)**.

#### Loading and Setup Logic

```mermaid
graph LR
    subgraph "Binary Loading (Code Space)"
        ELF["elfload.c"]
        BPRM["struct linux_binprm"]
        L_ELF["load_elf_binary()"]
        MAP["target_mmap()"]
    end

    subgraph "Memory Layout"
        GBASE["guest_base"]
        STACK["Guest Stack"]
        TEXT["Guest Text/Data"]
    end

    ELF --> BPRM
    BPRM --> L_ELF
    L_ELF --> MAP
    MAP --> TEXT
    MAP --> STACK
    GBASE -.-> TEXT
```
Sources: [linux-user/elfload.c:117-152](), [linux-user/qemu.h:174-192](), [linux-user/main.c:80-123]()

---

### Logging and Debugging

User-mode QEMU provides extensive logging facilities to trace guest execution.
*   **strace**: Enabled via `-strace`, this logs every guest syscall and its arguments in a format similar to the Linux `strace` utility. [linux-user/strace.c:26-36]().
*   **QEMU Log**: Standard `-d` options (like `cpu`, `in_asm`, `out_asm`) allow tracing the TCG translation and register state. [util/log.c:1-50]().

| Flag | File Pointer | Purpose |
| :--- | :--- | :--- |
| `-strace` | `linux-user/strace.c` | Traces guest syscalls. |
| `-d page` | `linux-user/mmap.c` | Logs guest memory mappings. |
| `-d cpu` | `linux-user/main.c` | Logs CPU state at syscall/trap entry. |

Sources: [linux-user/strace.c:1-25](), [linux-user/main.c:89-97](), [linux-user/syscall.c:134-145]()

---

