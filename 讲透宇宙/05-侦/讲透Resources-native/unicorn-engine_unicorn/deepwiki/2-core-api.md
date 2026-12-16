<!-- source: DeepWiki mcp.deepwiki.com · repo unicorn-engine/unicorn · page 2 Core API · fetched 2026-11-16 -->

# Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/uc_priv.h](include/uc_priv.h)
- [include/unicorn/m68k.h](include/unicorn/m68k.h)
- [include/unicorn/platform.h](include/unicorn/platform.h)
- [include/unicorn/sparc.h](include/unicorn/sparc.h)
- [include/unicorn/unicorn.h](include/unicorn/unicorn.h)
- [include/unicorn/x86.h](include/unicorn/x86.h)
- [qemu/include/exec/memory.h](qemu/include/exec/memory.h)
- [qemu/include/qemu/compiler.h](qemu/include/qemu/compiler.h)
- [qemu/include/qemu/host-utils.h](qemu/include/qemu/host-utils.h)
- [qemu/unicorn_common.h](qemu/unicorn_common.h)
- [samples/sample_ctl.c](samples/sample_ctl.c)
- [tests/unit/test_ctl.c](tests/unit/test_ctl.c)
- [tests/unit/test_mem.c](tests/unit/test_mem.c)
- [tests/unit/test_x86.c](tests/unit/test_x86.c)
- [uc.c](uc.c)

</details>



The Core API provides the foundation of Unicorn Engine, offering essential functions for emulating CPU architectures. It serves as the base for all language bindings and higher-level functionality. This document covers initialization, memory management, register access, emulation control, hooks, and context management.

For information on specific architecture support, see [Architecture Support](#3).

## API Design Overview

The Unicorn Core API centers around the `uc_engine` opaque type that represents an emulator instance. All operations are performed on this instance, with a typical usage pattern that involves initialization, configuration, emulation, and cleanup.

```mermaid
flowchart TB
    subgraph "Unicorn Engine API"
        Init["Initialization<br>(uc_open)"] --> Config["Configuration<br>(Memory/Registers)"]
        Config --> Hook["Hook Registration<br>(Optional)"]
        Hook --> Emulate["Emulation<br>(uc_emu_start)"]
        Emulate --> |"Error/Stop"| HandleEvent["Handle Event"]
        HandleEvent --> |"Continue"| Emulate
        HandleEvent --> |"Finished"| Cleanup["Cleanup<br>(uc_close)"]
        Emulate --> |"Complete"| Cleanup
    end
```

### API Component Structure

The Core API is organized into several functional groups:

| Category | Purpose | Key Functions |
|----------|---------|---------------|
| Initialization | Create and clean up emulator instances | `uc_open`, `uc_close` |
| Memory Management | Map, unmap, and modify memory regions | `uc_mem_map`, `uc_mem_write` |
| Register Access | Read and write CPU registers | `uc_reg_read`, `uc_reg_write` |
| Emulation Control | Start and stop emulation | `uc_emu_start`, `uc_emu_stop` |
| Hook System | Monitor and intercept events | `uc_hook_add`, `uc_hook_del` |
| Context Management | Save and restore CPU state | `uc_context_save`, `uc_context_restore` |
| Control Interface | Fine-grained control of engine | `uc_ctl` |

Sources: [include/unicorn/unicorn.h:24-110](), [uc.c:114-195]()

## Initialization and Configuration

### Creating an Emulator Instance

To use Unicorn, you first need to initialize an emulator instance with the `uc_open` function, specifying the architecture and mode:

```c
uc_err uc_open(uc_arch arch, uc_mode mode, uc_engine **uc);
```

Example architecture and mode combinations:
- x86 32-bit: `UC_ARCH_X86, UC_MODE_32` [include/unicorn/unicorn.h:102-141]()
- ARM Thumb: `UC_ARCH_ARM, UC_MODE_THUMB` [include/unicorn/unicorn.h:99-119]()
- MIPS 64-bit: `UC_ARCH_MIPS, UC_MODE_MIPS64` [include/unicorn/unicorn.h:101-138]()

When done, resources must be released with `uc_close`.

For details, see [Initialization and Configuration](#2.1).

Sources: [uc.c:310-494](), [uc.c:497-572]()

### Version Information

To check the Unicorn API version:

```c
unsigned int uc_version(unsigned int *major, unsigned int *minor);
```

The function returns the combined version number and optionally fills in the major and minor values.

Sources: [include/unicorn/unicorn.h:72-89](), [uc.c:115-124]()

### Error Handling

All API functions return an error code of type `uc_err`. Get a human-readable error message with `uc_strerror`. To get the last error from an engine instance, use `uc_errno`.

Sources: [uc.c:139-195](), [include/unicorn/unicorn.h:164-196]()

## Memory Management

Memory must be explicitly mapped before being used in emulation.

### Mapping Memory

To allocate and map a new memory region, use `uc_mem_map`. To map your existing memory buffer, use `uc_mem_map_ptr`.

Parameters:
- `address`: Starting address (must be aligned to page size) [qemu/unicorn_common.h:156-160]()
- `size`: Size of the region (must be multiple of page size)
- `perms`: Memory permissions (e.g., `UC_PROT_READ`, `UC_PROT_WRITE`, `UC_PROT_EXEC`).

For details, see [Memory Management](#2.2).

Sources: [uc.c:1229-1281](), [uc.c:1284-1305](), [tests/unit/test_mem.c:3-25]()

### Memory Access

Read from and write to emulated memory using `uc_mem_read` and `uc_mem_write`. These operations bypass guest CPU permissions and interact directly with the physical memory layer.

Sources: [uc.c:777-886](), [qemu/unicorn_common.h:20-30]()

## Register Access

### Basic Register Operations

Read from and write to CPU registers using `uc_reg_read` and `uc_reg_write`. The `regid` is architecture-specific (e.g., `UC_X86_REG_EAX` in `include/unicorn/x86.h`).

For details, see [Register Access](#2.3).

Sources: [uc.c:684-713](), [include/unicorn/x86.h:89-281]()

### Batch Register Operations

For efficiency when working with multiple registers, use `uc_reg_read_batch` and `uc_reg_write_batch`. These functions operate on multiple registers in a single call, avoiding repeated overhead.

Sources: [uc.c:575-627]()

## Emulation Control

### Starting and Stopping Emulation

Start emulating code with `uc_emu_start`. This enters the main TCG execution loop. Emulation can be stopped from a callback using `uc_emu_stop`.

For details, see [Emulation Control](#2.4).

Sources: [uc.c:952-1140](), [tests/unit/test_ctl.c:128-139]()

### Control Flow Diagram

```mermaid
sequenceDiagram
    participant App as Application
    participant UC as uc_engine (uc.c)
    participant TCG as TCG Loop (qemu/unicorn_common.h)
    
    App->>UC: uc_open(arch, mode, &uc)
    App->>UC: uc_mem_map(uc, addr, size, perms)
    App->>UC: uc_emu_start(uc, begin, until, timeout, count)
    activate UC
    UC->>TCG: vm_start(uc)
    loop Emulation
        TCG->>TCG: tcg_exec_init()
        TCG->>TCG: Execute TB (Translation Block)
    end
    TCG-->>UC: Stop condition/Error
    deactivate UC
    UC-->>App: uc_err result
    App->>UC: uc_close(uc)
```

Sources: [uc.c:952-1140](), [qemu/unicorn_common.h:13-17](), [qemu/unicorn_common.h:188-215]()

## Hook System

Hooks allow you to intercept and handle various events during emulation, such as instruction execution or memory access.

### Adding Hooks

```c
uc_err uc_hook_add(uc_engine *uc, uc_hook *hook, int type, void *callback, void *user_data, uint64_t begin, uint64_t end, ...);
```

For details, see [Hook System](#2.5).

Sources: [include/unicorn/unicorn.h:347-393](), [uc.c:1185-1226]()

### Hook Types

| Hook Type | Description |
|-----------|-------------|
| `UC_HOOK_CODE` | Instruction execution |
| `UC_HOOK_BLOCK` | Basic block entry |
| `UC_HOOK_MEM_READ` | Memory read access |
| `UC_HOOK_INTR` | CPU interrupts/exceptions |

Sources: [include/unicorn/unicorn.h:199-467](), [tests/unit/test_x86.c:181-208]()

## Context Management

Unicorn allows saving and restoring CPU state (registers and internal CPU flags) using `uc_context` objects.

For details, see [Context Management](#2.6).

Sources: [uc.c:630-681](), [include/uc_priv.h:70-73]()

## Control Interface (uc_ctl)

The `uc_ctl` API provides advanced engine control, including TCG buffer management and CPU model selection.

For details, see [Control Interface (uc_ctl)](#2.7).

Sources: [tests/unit/test_ctl.c:76-85](), [samples/sample_ctl.c:26-74]()

### uc_ctl Data Association

```mermaid
flowchart LR
    subgraph "uc_ctl Interface"
        CTL["uc_ctl()"]
        SetModel["uc_ctl_set_cpu_model()"]
        GetPage["uc_ctl_get_page_size()"]
    end

    subgraph "Core Entity Space (uc_struct)"
        UC["uc_engine (uc_struct)"]
        TP["target_page_size"]
        CPU["cpu->cpu_model_str"]
    end

    CTL --> UC
    SetModel --> CPU
    GetPage --> TP
```

Sources: [include/unicorn/unicorn.h:24-25](), [include/uc_priv.h:122-140](), [qemu/unicorn_common.h:156-160]()

---

