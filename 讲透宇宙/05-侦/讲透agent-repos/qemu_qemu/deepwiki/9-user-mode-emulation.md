<!-- source: DeepWiki mcp.deepwiki.com · repo qemu/qemu · page 9 User-Mode Emulation · fetched 2026-11-19 -->

# User-Mode Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bsd-user/arm/target_arch_elf.h](bsd-user/arm/target_arch_elf.h)
- [bsd-user/bsd-signal.h](bsd-user/bsd-signal.h)
- [bsd-user/bsdload.c](bsd-user/bsdload.c)
- [bsd-user/elfload.c](bsd-user/elfload.c)
- [bsd-user/freebsd/os-signal.h](bsd-user/freebsd/os-signal.h)
- [bsd-user/freebsd/target_os_thread.h](bsd-user/freebsd/target_os_thread.h)
- [bsd-user/i386/target_arch_elf.h](bsd-user/i386/target_arch_elf.h)
- [bsd-user/i386/target_arch_thread.h](bsd-user/i386/target_arch_thread.h)
- [bsd-user/main.c](bsd-user/main.c)
- [bsd-user/mmap.c](bsd-user/mmap.c)
- [bsd-user/qemu.h](bsd-user/qemu.h)
- [bsd-user/signal-common.h](bsd-user/signal-common.h)
- [bsd-user/signal.c](bsd-user/signal.c)
- [bsd-user/x86_64/target_arch_elf.h](bsd-user/x86_64/target_arch_elf.h)
- [bsd-user/x86_64/target_arch_thread.h](bsd-user/x86_64/target_arch_thread.h)
- [include/elf.h](include/elf.h)
- [include/user/cpu_loop.h](include/user/cpu_loop.h)
- [include/user/mmap.h](include/user/mmap.h)
- [include/user/signal.h](include/user/signal.h)
- [linux-user/elfload.c](linux-user/elfload.c)
- [linux-user/fd-trans.c](linux-user/fd-trans.c)
- [linux-user/fd-trans.h](linux-user/fd-trans.h)
- [linux-user/flat.h](linux-user/flat.h)
- [linux-user/flatload.c](linux-user/flatload.c)
- [linux-user/ioctls.h](linux-user/ioctls.h)
- [linux-user/linux_loop.h](linux-user/linux_loop.h)
- [linux-user/linuxload.c](linux-user/linuxload.c)
- [linux-user/loader.h](linux-user/loader.h)
- [linux-user/main.c](linux-user/main.c)
- [linux-user/mmap.c](linux-user/mmap.c)
- [linux-user/qemu.h](linux-user/qemu.h)
- [linux-user/signal-common.h](linux-user/signal-common.h)
- [linux-user/signal.c](linux-user/signal.c)
- [linux-user/strace.c](linux-user/strace.c)
- [linux-user/strace.h](linux-user/strace.h)
- [linux-user/strace.list](linux-user/strace.list)
- [linux-user/syscall.c](linux-user/syscall.c)
- [linux-user/syscall_defs.h](linux-user/syscall_defs.h)
- [linux-user/syscall_types.h](linux-user/syscall_types.h)
- [linux-user/trace-events](linux-user/trace-events)
- [linux-user/uname.c](linux-user/uname.c)
- [linux-user/uname.h](linux-user/uname.h)
- [linux-user/user-internals.h](linux-user/user-internals.h)
- [linux-user/user-mmap.h](linux-user/user-mmap.h)
- [linux-user/vm86.c](linux-user/vm86.c)
- [tests/tcg/arm/hello-arm.c](tests/tcg/arm/hello-arm.c)

</details>



User-Mode Emulation in QEMU enables running binaries compiled for a different CPU architecture (target) on a host system without full machine emulation. Instead of simulating entire hardware, it implements the target user-space ABI and kernel interfaces, allowing cross-architecture application execution with native host OS services.

This page outlines the high-level structure and key components of user-mode emulation, describing ELF loading, CPU emulation, syscall translation, memory management, and signal handling. Detailed information and target-specific implementations are available in the child pages for Linux user emulation and BSD user emulation.

- For details, see [Linux User Emulation](#9.1)
- For details, see [BSD User Emulation](#9.2)

## Architecture Overview

QEMU’s user-mode emulation is separated principally into two directories, distinguishing Linux and BSD target environments:

- `linux-user/` — Implements Linux ABI and syscall semantics [linux-user/main.c:1-60]()
- `bsd-user/` — Implements BSD system call and ABI emulation [bsd-user/main.c:1-55]()

Both utilize QEMU’s Tiny Code Generator (TCG) to perform dynamic translation of target instructions into host machine code, forming the core of CPU emulation.

```mermaid
graph TD
    subgraph "QEMU_User-Mode_Process"
        TB["Target_Binary"] --> ELF["load_elf_binary()<br/>linux-user/elfload.c"]
        ELF --> MM["target_mmap()<br/>linux-user/mmap.c"]
        ELF --> CPUINIT["init_task_state()<br/>linux-user/main.c"]
        CPUINIT --> LOOP["cpu_loop()<br/>include/user/cpu_loop.h"]
        LOOP --> TCGEN["TCG_Translation<br/>accel/tcg/"]
        LOOP --> SYSCALL["do_syscall()<br/>linux-user/syscall.c"]
        SYSCALL --> HOSTSYSCALL["Host_Syscalls"]
        LOOP --> SIGNAL_HDLR["host_signal_handler()<br/>linux-user/signal.c"]
        SIGNAL_HDLR --> HOSTSIGNAL["Host_Signals"]
        LOOP --> PEND_SIG["process_pending_signals()"]
        PEND_SIG --> TARGET_SIG["Target_Signal_Handlers"]
    end
```

Sources: [linux-user/main.c:143-226](), [linux-user/elfload.c:1-100](), [bsd-user/main.c:106-150](), [linux-user/syscall.c:1-40]()

## Core Components

### ELF Binary Loading

User-mode emulation must load target binaries into an emulated virtual address space respecting the target’s ELF format and memory layout. The main ELF loading logic parses headers, allocates target memory segments with `target_mmap()` ([linux-user/mmap.c:177-243]()), and sets up initial stack and execution contexts via helper routines.

Key steps in binary loading include:
1. **ELF Parsing:** Parsing headers and program segments (`linux-user/elfload.c`) [linux-user/elfload.c:189-250]().
2. **Memory Allocation:** Mapping target memory segments using `target_mmap()` for `.text`, `.data`, and `.bss` [linux-user/mmap.c:177-243]().
3. **Data Loading:** Copying program data into allocated virtual address regions.
4. **Stack Setup:** Preparing auxiliary vectors, environment variables, and argument tables [linux-user/qemu.h:27-74]().
5. **CPU Initialization:** Setting up registers and initial CPU state [linux-user/main.c:192-226]().

#### ELF Loading Flow

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant LoaderExec as "loader_exec()"
    participant LoadELF as "load_elf_binary()"
    participant TargetMmap as "target_mmap()"
    participant InitThread as "init_task_state()"
    
    Main->>LoaderExec: Load target binary
    LoaderExec->>LoadELF: Parse ELF headers
    LoadELF->>TargetMmap: Allocate memory segments
    LoadELF->>LoadELF: Setup stack and aux vectors
    LoadELF->>InitThread: Initialize CPU & TaskState
    InitThread->>InitThread: Prepare CPU for execution
```

Sources: [linux-user/elfload.c:189-250](), [linux-user/mmap.c:177-243](), [linux-user/main.c:192-226]()

### CPU Emulation Loop and Translation

QEMU uses TCG (Tiny Code Generator) to emulate CPU instructions for the target architecture.

- The `cpu_loop()` function drives execution across target architectures [bsd-user/main.c:146-149]().
- TCG translates target instructions into host machine code in translation blocks (TBs).
- On encountering system calls, traps, or signals, control is returned to user-mode handling functions.

```mermaid
graph TD
    CPU_LOOP["cpu_loop()<br/>target specific"] --> TCG_GEN["tb_gen_code()<br/>accel/tcg/"]
    TCG_GEN --> TCG_CODE["tcg_gen_code()"]
    CPU_LOOP --> SYSCALL_HANDLER["do_syscall()<br/>linux-user/syscall.c"]
    CPU_LOOP --> SIGNAL_PROC["process_pending_signals()<br/>linux-user/signal.c"]
```

Sources: [bsd-user/main.c:146-149](), [linux-user/signal.c:183-228]()

### System Call Translation

User-mode emulation intercepts target system calls, translates their parameters, and executes equivalent host system calls ensuring ABI compatibility.

- `do_syscall()` dispatches syscalls based on `TARGET_NR_*` syscall numbers defined in `syscall_defs.h` [linux-user/syscall.c:1-40](), [linux-user/syscall_defs.h:1-20]().
- It converts parameters, calls safe host syscall wrappers, and converts return values.
- Errors are mapped from host `errno` to target `errno` conventions.

#### Syscall Dispatch Flow

```mermaid
graph TD
    "Target Syscall Instruction" --> "cpu_loop()"
    "cpu_loop()" --> "do_syscall()"
    "do_syscall()" --> "Syscall Switch"
    
    subgraph "Syscall Switch"
     direction LR
     READ["TARGET_NR_read<br/>safe_read()"]
     WRITE["TARGET_NR_write<br/>safe_write()"]
     OPENAT["TARGET_NR_openat<br/>do_guest_openat()"]
     MMAP["TARGET_NR_mmap<br/>target_mmap()"]
    end
    
    READ --> ERR_MAP["host_to_target_errno()"]
    WRITE --> ERR_MAP
    OPENAT --> ERR_MAP
    MMAP --> ERR_MAP
    
    ERR_MAP --> "Return to cpu_loop"
```

Sources: [linux-user/syscall.c:1-40](), [linux-user/syscall_defs.h:1-30](), [linux-user/qemu.h:176-180]()

### Memory Management and Address Space

Emulating a target process’s memory space requires mapping and protecting memory regions consistent with target semantics.

- `target_mmap()` manages virtual memory mappings emulating the target’s address space, using locking via `mmap_lock()` [linux-user/mmap.c:40-58]().
- Memory protection changes are applied by `target_mprotect()` [linux-user/mmap.c:177-205]().
- Heap management and `brk` space expansion are handled by `do_brk()` [linux-user/qemu.h:176]().

#### Memory Management Interaction

```mermaid
graph TD
    TGT_MMAP["target_mmap()"] --> VALIDATE["validate_prot_to_pageflags()"]
    VALIDATE --> RANGECHECK["guest_range_valid_untagged()"]
    RANGECHECK --> VMA_FIND["mmap_find_vma()"]
    VMA_FIND --> HOST_MMAP["Host mmap()"]
    HOST_MMAP --> PAGEFLAGS["page_set_flags()"]
    
    TARGET_VA["Target Virtual Address"] --> UNTAG["g2h_untagged()"]
    UNTAG --> OFFSET["+ guest_base"]
    OFFSET --> HOST_VA["Host Virtual Address"]
```

Sources: [linux-user/mmap.c:40-155](), [linux-user/mmap.c:177-205](), [linux-user/qemu.h:176]()

### Signal Handling

QEMU’s user-mode emulation implements signals by intercepting host OS signals and delivering them as target signals to the emulated process:

- `host_signal_handler()` intercepts host signals [linux-user/signal.c:47-55]().
- It translates the signal number between host and target with `host_to_target_signal()` [linux-user/signal.c:74-84]().
- Signals are recorded in `TaskState.sigtab` and processed upon returning to the guest [linux-user/qemu.h:138-140]().
- `do_sigprocmask()` manages signal masks [linux-user/signal.c:205-228]().

#### Signal Delivery Flow

```mermaid
graph TD
    HOST_SIGNAL["Host Signal Raised"] --> HANDLER["host_signal_handler()<br/>linux-user/signal.c"]
    HANDLER --> SIG_TRANSLATE["host_to_target_signal()"]
    SIG_TRANSLATE --> QUEUE["Queue signal in TaskState.sigtab"]
    QUEUE --> BLOCK_SIG["block_signals()"]
    BLOCK_SIG --> CPU_LOOP_EXIT["cpu_loop_exit()"]
    CPU_LOOP_EXIT --> PENDING_SIG["process_pending_signals()"]
    PENDING_SIG --> SETUP_FRAME["setup_frame()<br/>Arch-specific"]
    SETUP_FRAME --> TARGET_HANDLER["Target Signal Handler"]
```

The `TaskState` structure [linux-user/qemu.h:103-174]() maintains signal masks, pending signals, sigaltstack info, and thread-specific state.

Sources: [linux-user/signal.c:47-228](), [linux-user/qemu.h:103-174]()

## Implementation Details and Internal Data Structures

### TaskState Structure

The `TaskState` structure tracks per-thread emulation state including [linux-user/qemu.h:103-174][]:
- Emulated thread ID (`ts_tid`)
- Signal handling state (signal masks, sigaltstack, pending signals)
- Pointer to loaded image info (`*info`)
- Syscall dispatch state and restart control

### image_info Structure

Stores ELF loading details and memory layout for the target process [linux-user/qemu.h:27-74][]:
- Segment limits for code, data, `brk`, stack
- Auxiliary vector and environment pointers
- ELF flags and personality information

### Directory Structure

- `linux-user/` contains syscall dispatch (`syscall.c`), ELF loading (`elfload.c`), signal handling (`signal.c`), and memory management (`mmap.c`).
- `bsd-user/` provides parallel functionality for BSD targets including FreeBSD syscall emulation and signal handling.

For comprehensive target-specific details, see the child pages:
- [Linux User Emulation](#9.1)
- [BSD User Emulation](#9.2)

---

Sources:  
[linux-user/main.c:143-226](), [linux-user/elfload.c:1-100](), [linux-user/syscall.c:1-40](), [linux-user/mmap.c:40-205](), [linux-user/signal.c:47-228](), [linux-user/qemu.h:27-174](), [bsd-user/main.c:106-150]()

---

