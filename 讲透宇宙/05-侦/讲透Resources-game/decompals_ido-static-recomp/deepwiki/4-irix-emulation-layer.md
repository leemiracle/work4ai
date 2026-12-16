<!-- source: DeepWiki mcp.deepwiki.com · repo decompals/ido-static-recomp · page 4 IRIX Emulation Layer · fetched 2026-11-16 -->

# IRIX Emulation Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [helpers.h](helpers.h)
- [libc_impl.c](libc_impl.c)
- [libc_impl.h](libc_impl.h)

</details>



The IRIX Emulation Layer provides a compatibility environment that allows recompiled MIPS binaries to execute on modern host operating systems. Since the original IDO toolchain was built for IRIX, it relies on specific MIPS-ABI behaviors, IRIX-specific `libc` structures, and a big-endian memory model. This layer, primarily implemented in `libc_impl.c` and `libc_impl.h`, intercepts guest system calls and library function calls, translating them into equivalent host operations while maintaining the guest's internal state.

### System Architecture Overview

The emulation layer acts as a bridge between the recompiled code (which expects a MIPS/IRIX environment) and the host system. It manages a dedicated guest memory region and provides "wrapper" functions that simulate the IRIX C library.

**Emulation Bridge Logic**
```mermaid
graph TD
    subgraph "Guest Space (MIPS/IRIX)"
        A["Recompiled Code"] -- "JAL to libc" --> B["extern_functions[]"]
        C["Guest Stack/Heap"]
        D["FILE_irix / irix_stat"]
    end

    subgraph "Emulation Layer (libc_impl.c)"
        B --> E["wrapper_functions"]
        E -- "Byte-swap / Path Map" --> F["Host Logic"]
        F -- "Update Guest State" --> C
    end

    subgraph "Host Space"
        F --> G["Native libc / System Calls"]
    end
```
Sources: [libc_impl.c:40-42](), [libc_impl.h:12-13]()

---

### Guest Memory Model and Initialization

The guest operates within a fixed 512MB memory region starting at `MEM_REGION_START` (`0xfb00000`) [libc_impl.c:57-58](). This region is reserved using `mmap` to ensure that guest pointers (which are 32-bit) remain valid and isolated from the host's own memory space.

Key components of this model include:
*   **Initialization**: The `setup_libc_data` function populates the guest memory with essential IRIX data structures, such as the `ctype` table and standard I/O buffers [libc_impl.c:17-18]().
*   **Byte Swapping**: To handle the big-endian nature of the original binaries on little-endian hosts, the system uses XOR-based address transformation macros (`MEM_U8`, `MEM_U16`, etc.) defined in `helpers.h` [helpers.h:6-13]().

For details on the memory layout and initialization sequence, see **[Guest Memory Model and Initialization](#4.1)**.

---

### Memory Management Wrappers

The recompiled binaries cannot use the host's `malloc` directly because they require memory addresses within the 32-bit guest range. `libc_impl.c` implements a custom bin-based allocator that manages the guest heap.

*   **`wrapper_malloc`**: Allocates memory from the guest region, using power-of-two bins for efficiency [libc_impl.h:20]().
*   **`wrapper_sbrk`**: Manages the guest program break, allowing the guest to expand its heap space [libc_impl.h:19]().
*   **Internal Tracking**: Uses an 8-byte block header to track allocation sizes within the guest memory [libc_impl.c:106-110]().

For details on the guest allocator implementation, see **[Memory Management Wrappers](#4.2)**.

---

### File I/O and System Call Wrappers

IRIX uses a specific layout for the `FILE` structure (`struct FILE_irix`) that differs from modern implementations [libc_impl.c:134-141](). The emulation layer provides wrappers that synchronize these guest structures with host file descriptors.

**I/O Translation Flow**
| Guest Entity | Host Entity | Translation Mechanism |
| :--- | :--- | :--- |
| `FILE_irix` | `FILE*` | `wrapper_fopen` maps guest pointers to host handles [libc_impl.h:63]() |
| `/usr/include` | `USR_INCLUDE` | Path redirection via `usr_include_redirect` [libc_impl.c:205]() |
| `irix_stat` | `struct stat` | Field-by-field copy in `wrapper_stat` [libc_impl.h:55]() |

The layer also handles process control, including `fork` and `signal` handling, using a trampoline system to bridge host signals back into recompiled guest functions [libc_impl.c:143-150]().

For details on I/O and system calls, see **[File I/O and System Call Wrappers](#4.3)**.

---

### String, Math, and Variadic Wrappers

Because MIPS passes variadic arguments differently than modern x86_64 or ARM64 ABIs, the emulation layer includes a custom `_mprintf` engine [libc_impl.h:27](). This engine manually parses the guest stack (pointed to by the guest `sp` register) to extract arguments according to MIPS calling conventions.

*   **String Functions**: Wrappers like `wrapper_strtok` maintain internal state at fixed guest addresses (`STRTOK_DATA_ADDR`) to match IRIX behavior [libc_impl.c:107]().
*   **Math**: Provides 64-bit arithmetic helpers (`__ll_mul`, `__ll_div`) that the recompiled code calls to perform long-long operations [libc_impl.h:121-122]().

For details on string manipulation and MIPS-ABI-aware variadics, see **[String, Math, and Variadic Wrappers](#4.4)**.

---
Sources: [libc_impl.c:1-150](), [libc_impl.h:1-125](), [helpers.h:1-14]()

---

