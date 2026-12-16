<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/xboxrecomp · page 4 Xbox Kernel HLE · fetched 2026-11-16 -->

# Xbox Kernel HLE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/technical/kernel-replacement.md](docs/technical/kernel-replacement.md)
- [src/kernel/kernel.h](src/kernel/kernel.h)
- [src/kernel/kernel_bridge.c](src/kernel/kernel_bridge.c)
- [src/kernel/kernel_path.c](src/kernel/kernel_path.c)

</details>



The `xbox_kernel` library provides a High-Level Emulation (HLE) layer that replaces the original Xbox kernel. It maps over 147 kernel ordinals to equivalent Win32 or POSIX functionality, allowing recompiled game code to interact with system services (memory, files, threads) without requiring the original kernel binary.

## Kernel Bridge Architecture

The bridge acts as the interface between the translated x86 code and the native host environment. Because the Xbox kernel uses ordinal-based imports rather than named exports, the bridge must resolve these ordinals at runtime.

### Synthetic VA Scheme
To intercept kernel calls, the library uses a synthetic Virtual Address (VA) scheme. During initialization, the kernel thunk table (typically at `0x0036B7C0`) is patched. Each function ordinal is replaced with a synthetic address in the `0xFE000000` range [src/kernel/kernel_bridge.c:18-22]().

When the recompiled code performs an indirect call through this table, the `RECOMP_ICALL` dispatcher identifies the `0xFE000000` range and routes the execution to `kernel_thunk_dispatch` [src/kernel/kernel_bridge.c:510-525]().

### Data vs Function Exports
While most ordinals are functions, some are **Data Exports** (e.g., `KeTickCount`, `XboxHardwareInfo`). These cannot use synthetic VAs because the game dereferences them directly. The bridge allocates a "Kernel Data Area" at `XBOX_KERNEL_DATA_BASE` to house these structures [src/kernel/kernel_bridge.c:62-64]().

**Kernel Bridge Initialization Sequence**
1.  **Memory Mapping**: Xbox RAM is initialized.
2.  **Data Initialization**: `kernel_data_init` populates hardware info and version structs [src/kernel/kernel_bridge.c:100-155]().
3.  **Thunk Patching**: `xbox_kernel_bridge_init` iterates through the XBE thunk table, replacing ordinals with either synthetic function VAs or real data VAs [src/kernel/kernel_bridge.c:531-560]().

**Entity Mapping: Bridge Components**
```mermaid
graph TD
    subgraph "Code Entity Space"
        K_INIT["xbox_kernel_bridge_init()"]
        K_DISP["kernel_thunk_dispatch()"]
        K_DATA["kernel_data_init()"]
        S_VA["KERNEL_VA_BASE (0xFE000000)"]
        D_VA["XBOX_KERNEL_DATA_BASE"]
    end

    subgraph "Logical Concept"
        INIT["Bridge Initialization"]
        DISP["Ordinal Dispatcher"]
        DATA["Kernel Data Exports"]
    end

    K_INIT --> INIT
    K_DISP --> DISP
    K_DATA --> DATA
    S_VA --> DISP
    D_VA --> DATA
```
Sources: [src/kernel/kernel_bridge.c:18-26](), [src/kernel/kernel_bridge.c:52-64](), [src/kernel/kernel_bridge.c:531-560]()

For details on argument marshaling and stack cleanup, see [Kernel Bridge and Thunk Dispatch](#4.1).

---

## Functional Areas

### Memory Management
The Xbox kernel uses a flat memory model. To ensure compatibility with recompiled `MEM32` macros, all HLE allocations (e.g., `MmAllocateContiguousMemory`, `ExAllocatePool`) use a custom bump allocator that operates within the 64MB/128MB Xbox VA space [src/kernel/kernel_memory.c](). This prevents the host OS from returning 64-bit pointers that the recompiled 32-bit code cannot handle.

For details, see [Memory Management](#4.2).

### File I/O and Path Translation
Xbox games use device-specific paths (e.g., `D:\game.xwb`, `\Device\CdRom0\`). The HLE layer provides `xbox_translate_path` to map these to host filesystem paths based on `path_rule` definitions [src/kernel/kernel_path.c:37-60](). It handles translation for game data (`D:\`), save data (`T:\`, `U:\`), and cache (`Z:\`).

For details, see [File I/O and Path Translation](#4.3).

### Threading and Synchronization
The kernel implements NT primitives like `KeWaitForSingleObject`, `KeSetEvent`, and `PsCreateSystemThreadEx`. While the Xbox is multi-threaded, the recompiler often targets a cooperative single-thread model or maps these to native `pthreads`/`Win32` threads depending on the platform abstraction layer [src/kernel/kernel_thread.c]().

For details, see [Threading, Synchronization, and Other Kernel Services](#4.4).

### Platform Abstraction Layer (PAL)
To support both Windows and Linux, the kernel HLE relies on `xbox_winnt.h` and `win32_compat.c`. This layer defines the NT vocabulary (`NTSTATUS`, `HANDLE`, `LARGE_INTEGER`) and provides POSIX implementations of Windows-specific primitives [src/platform/xbox_winnt.h]().

For details, see [Platform Abstraction Layer](#4.5).

---

## Summary of Kernel Mapping

| Functional Area | Primary File | Key Code Entities |
| :--- | :--- | :--- |
| **Bridge** | `kernel_bridge.c` | `kernel_thunk_dispatch`, `STACK_ARG` |
| **Memory** | `kernel_memory.c` | `MmAllocateContiguousMemory`, `xbox_HeapAlloc` |
| **I/O** | `kernel_path.c` | `xbox_translate_path`, `s_rules` |
| **Sync** | `kernel_sync.c` | `KeWaitForSingleObject`, `NtCreateEvent` |
| **Types** | `kernel.h` | `XBOX_ANSI_STRING`, `XBOX_IO_STATUS_BLOCK` |

**System Flow: Kernel Call Interception**
```mermaid
sequenceDiagram
    participant G as Game Code (Recompiled)
    participant I as ICALL Dispatcher
    participant B as Kernel Bridge
    participant H as Host OS (Win32/POSIX)

    G->>I: call [ThunkTable + offset] (Synthetic VA)
    I->>B: kernel_thunk_dispatch(ordinal)
    Note over B: Read args using STACK_ARG(n)<br/>Translate VA to Native
    B->>H: Native System Call (e.g., CreateFile)
    H-->>B: Return Status/Handle
    Note over B: Write result to g_eax<br/>Update XBOX_IO_STATUS_BLOCK
    B-->>G: Return to Recompiled Code
```
Sources: [src/kernel/kernel_bridge.c:510-525](), [docs/technical/kernel-replacement.md:116-152]()

## Child Pages
*   [Kernel Bridge and Thunk Dispatch](#4.1)
*   [Memory Management](#4.2)
*   [File I/O and Path Translation](#4.3)
*   [Threading, Synchronization, and Other Kernel Services](#4.4)
*   [Platform Abstraction Layer](#4.5)

---

