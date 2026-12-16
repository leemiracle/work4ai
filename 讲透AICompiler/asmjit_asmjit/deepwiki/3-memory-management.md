<!-- source: DeepWiki mcp.deepwiki.com · repo asmjit/asmjit · page 3 Memory Management · fetched 2026-11-17 -->

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-config.json](.github/workflows/build-config.json)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [asmjit/core.h](asmjit/core.h)

</details>



## Purpose and Scope

This document describes AsmJit's memory management system for executable code generation and execution. It covers the three-layer architecture that manages virtual memory allocation, page tracking, and executable code lifecycle. For information about arena-based memory allocation used internally by AsmJit's data structures, see [Memory Management](#3).

The memory management system provides:
- Cross-platform virtual memory abstraction.
- Page-granular allocation with malloc-like API.
- W^X security compliance through dual mapping.
- Automatic handling of platform-specific constraints.

## Architecture Overview

AsmJit's memory management consists of three layers with increasing abstraction:

```mermaid
graph TB
    subgraph "Layer 3: High-Level Runtime"
        JR["JitRuntime<br/>asmjit/core/jitruntime.h<br/>add() / release()"]
        CH["CodeHolder<br/>asmjit/core/codeholder.h"]
    end
    
    subgraph "Layer 2: Page Management"
        JA["JitAllocator<br/>asmjit/core/jitallocator.h<br/>alloc() / write() / release()"]
        SPAN["JitAllocator::Span<br/>RW + RX pointers"]
        BITSET["BitSet<br/>Page usage tracking"]
    end
    
    subgraph "Layer 1: OS Abstraction"
        VM["VirtMem namespace<br/>asmjit/core/virtmem.h"]
        WIN["Windows<br/>VirtualAlloc/Free"]
        POSIX["POSIX<br/>mmap/munmap"]
        HAIKU["Haiku<br/>create_area"]
    end
    
    subgraph "W^X Security"
        DM["Dual Mapping<br/>Same physical memory<br/>Two virtual addresses"]
        RW["RW Mapping<br/>Code generation"]
        RX["RX Mapping<br/>Code execution"]
    end
    
    JR -->|uses| JA
    CH -->|added to| JR
    JA -->|allocates| SPAN
    SPAN -->|contains| RW
    SPAN -->|contains| RX
    JA -->|uses| BITSET
    JA -->|calls| VM
    JA -->|may use| DM
    DM -->|creates| RW
    DM -->|creates| RX
    VM -->|implements| WIN
    VM -->|implements| POSIX
    VM -->|implements| HAIKU
```

**Architecture Layers:**

| Layer | Component | Purpose | API Style |
|-------|-----------|---------|-----------|
| 1 | `VirtMem` namespace | OS virtual memory operations | Page-granular, platform-specific |
| 2 | `JitAllocator` | Page management and tracking | malloc-like, byte-granular |
| 3 | `JitRuntime` | Code lifecycle management | High-level, integrated with `CodeHolder` |

Sources: [asmjit/core.h:53-72](), [asmjit/core.h:121-160]()

## Virtual Memory Layer

The `VirtMem` namespace provides low-level, cross-platform virtual memory operations. It wraps platform-specific APIs into a unified interface. For details, see [Virtual Memory Layer](#3.1).

```mermaid
graph TB
    VM["VirtMem namespace<br/>asmjit/core/virtmem.h"]
    
    subgraph "Core Functions"
        ALLOC["VirtMem::alloc()<br/>Allocate virtual memory"]
        RELEASE["VirtMem::release()<br/>Free virtual memory"]
        PROTECT["VirtMem::protect()<br/>Change memory protection"]
        DUALMEM["VirtMem::allocDualMapping()<br/>Create RW+RX mappings"]
        RELEASEDUAL["VirtMem::releaseDualMapping()<br/>Free dual mappings"]
    end
    
    subgraph "Platform Implementations"
        WIN_IMPL["Windows<br/>VirtualAlloc()<br/>VirtualFree()<br/>VirtualProtect()"]
        POSIX_IMPL["POSIX<br/>mmap()<br/>munmap()<br/>mprotect()"]
        HAIKU_IMPL["Haiku<br/>create_area()<br/>delete_area()<br/>set_area_protection()"]
    end
    
    subgraph "Dual Mapping Support"
        SHM["shm_open()<br/>Linux/NetBSD"]
        MEMFD["memfd_create()<br/>Linux"]
        REMAP["mremap(MAP_REMAPDUP)<br/>NetBSD"]
        ANON["shm_open(SHM_ANON)<br/>BSD"]
    end
    
    VM --> ALLOC
    VM --> RELEASE
    VM --> PROTECT
    VM --> DUALMEM
    VM --> RELEASEDUAL
    
    ALLOC -.Windows.-> WIN_IMPL
    ALLOC -.POSIX.-> POSIX_IMPL
    ALLOC -.Haiku.-> HAIKU_IMPL
    
    DUALMEM --> SHM
    DUALMEM --> MEMFD
    DUALMEM --> REMAP
    DUALMEM --> ANON
```

### Platform-Specific Memory Operations

The `VirtMem` namespace abstracts the following operations:

| Function | Windows | POSIX | Haiku |
|----------|---------|-------|-------|
| Allocate | `VirtualAlloc()` | `mmap()` | `create_area()` |
| Release | `VirtualFree()` | `munmap()` | `delete_area()` |
| Protect | `VirtualProtect()` | `mprotect()` | `set_area_protection()` |

Sources: [CMakeLists.txt:71-75](), [asmjit/core.h:121-160]()

## JitAllocator

`JitAllocator` provides a middle layer between page-granular `VirtMem` operations and byte-granular code allocation. It manages pools of virtual memory pages and tracks usage with bit arrays. For details, see [JIT Allocator](#3.2).

```mermaid
graph TB
    JA["JitAllocator<br/>asmjit/core/jitallocator.h"]
    
    subgraph "Public API"
        ALLOC_API["JitAllocator::alloc(Span& out, size)<br/>Returns RW+RX span"]
        WRITE_API["JitAllocator::write(lambda)<br/>Ensures writability"]
        QUERY_API["JitAllocator::query(Span& out, rx_ptr)<br/>Reconstruct span from RX"]
        RELEASE_API["JitAllocator::release(rx_ptr)<br/>Free allocation"]
    end
    
    subgraph "Internal State"
        SPAN_DEF["JitAllocator::Span struct<br/>rx() - Execute pointer<br/>rw() - Write pointer"]
        POOL["Memory pools<br/>Allocated page blocks"]
        BITSET_USE["BitSet<br/>Track used bytes<br/>per page"]
        BITSET_STOP["BitSet<br/>Track allocation<br/>boundaries"]
    end
    
    subgraph "Memory Strategy"
        DUAL_MAP["Dual mapping enabled?"]
        RWX_MODE["Single RWX mapping"]
        RW_RX_MODE["Separate RW + RX mappings"]
    end
    
    JA --> ALLOC_API
    JA --> WRITE_API
    JA --> QUERY_API
    JA --> RELEASE_API
    
    ALLOC_API --> SPAN_DEF
    ALLOC_API --> POOL
    ALLOC_API --> BITSET_USE
    ALLOC_API --> BITSET_STOP
    
    ALLOC_API --> DUAL_MAP
    DUAL_MAP -->|Yes| RW_RX_MODE
    DUAL_MAP -->|No| RWX_MODE
    
    WRITE_API --> DUAL_MAP
```

### JitAllocator Memory Model

`JitAllocator` maintains pools of virtual memory organized into blocks. Each block is tracked using two bit arrays:

1. **Used Bits** - Mark which bytes in the block are allocated.
2. **Stop Bits** - Mark the last byte of each allocation.

Sources: [asmjit/core.h:121-160](), [CMakeLists.txt:75]()

## JitRuntime

`JitRuntime` is the high-level interface for managing executable code. It integrates with `CodeHolder` and handles the complete lifecycle from code generation to execution. For details, see [JIT Runtime](#3.3).

```mermaid
graph TB
    JR["JitRuntime<br/>asmjit/core/jitruntime.h"]
    
    subgraph "Public Interface"
        ADD["JitRuntime::add(fn_ptr, CodeHolder)<br/>Relocate and copy code"]
        RELEASE["JitRuntime::release(fn_ptr)<br/>Free executable code"]
        ENV["JitRuntime::environment()<br/>Target environment"]
        CPUFEAT["JitRuntime::cpu_features()<br/>Detected CPU features"]
    end
    
    subgraph "Internal Components"
        ALLOC["JitAllocator<br/>Manages executable memory"]
        TARGET["Target interface<br/>Base class for runtimes"]
    end
    
    subgraph "Code Processing"
        FLATTEN["CodeHolder::flatten()<br/>Assign section offsets"]
        RESOLVE["resolve_cross_section_fixups()<br/>Fix cross-section refs"]
        RELOCATE["relocate_to_base()<br/>Patch absolute addresses"]
        COPY["copy_flattened_data()<br/>Copy to executable memory"]
    end
    
    JR --> ADD
    JR --> RELEASE
    JR --> ENV
    JR --> CPUFEAT
    
    JR -.inherits.-> TARGET
    JR -->|uses| ALLOC
    
    ADD --> FLATTEN
    FLATTEN --> RESOLVE
    RESOLVE --> RELOCATE
    RELOCATE --> COPY
    
    COPY -->|writes to| ALLOC
```

### JitRuntime Usage Pattern

The typical workflow with `JitRuntime`:

1. **Initialize** - Create `JitRuntime` instance.
2. **Generate** - Use `CodeHolder` and emitters to generate code.
3. **Add** - Call `JitRuntime::add()` to relocate and copy code to executable memory.
4. **Execute** - Call the returned function pointer.
5. **Release** - Call `JitRuntime::release()` when done.

Sources: [asmjit/core.h:53-72](), [asmjit/core.h:121-160]()

## Dual Mapping and W^X Security

Modern operating systems enforce W^X (Write XOR Execute) policies, which prevent memory pages from being both writable and executable simultaneously. AsmJit addresses this through dual mapping.

### Dual Mapping Technique

Dual mapping creates two virtual memory mappings to the same physical memory with different permissions:

```mermaid
graph LR
    subgraph "Physical Memory"
        PHYS["Physical Pages<br/>RAM"]
    end
    
    subgraph "Virtual Address Space"
        RW["RW Mapping<br/>Virtual Address 1<br/>Read + Write<br/>Used by JIT compiler"]
        RX["RX Mapping<br/>Virtual Address 2<br/>Read + Execute<br/>Used by application"]
    end
    
    RW -.maps to.-> PHYS
    RX -.maps to.-> PHYS
    
    JIT_WRITE["JIT writes code<br/>via RW address"]
    APP_EXEC["App executes code<br/>via RX address"]
    
    JIT_WRITE --> RW
    APP_EXEC --> RX
```

**Benefits:**
- No need to change page permissions during execution.
- Thread-safe in multi-threaded environments.
- Complies with hardened OS policies (e.g., macOS Hardened Runtime, Linux SELinux).
- Eliminates race conditions between code generation and execution.

### Platform-Specific Dual Mapping

Different platforms provide different mechanisms for dual mapping:

| Platform | Mechanism | Requirements |
|----------|-----------|--------------|
| Linux | `memfd_create()` | Kernel 3.17+ |
| Linux/NetBSD | `shm_open()` | librt (conditionally linked) |
| BSD | `shm_open(SHM_ANON)` | Native support |
| NetBSD | `mremap(MAP_REMAPDUP)` | No file descriptor needed |
| Windows | `CreateFileMapping()` | Native support |

Sources: [CMakeLists.txt:71](), [CMakeLists.txt:450-500]()

## Build Configuration

Memory management features can be configured at build time:

### CMake Options

| Option | Default | Description |
|--------|---------|-------------|
| `ASMJIT_NO_JIT` | OFF | Disables `VirtMem`, `JitAllocator`, and `JitRuntime` |
| `ASMJIT_NO_SHM_OPEN` | OFF | Disables `shm_open()` support |

### Platform Dependencies

The build system automatically detects and links required libraries:

**Linux/NetBSD (if dual mapping enabled):**
- Checks if `shm_open()` is in libc.
- Links `librt` if `shm_open()` requires it.

**All Platforms:**
- Links pthread support for thread-safe operations.
- Windows: No extra dependencies.
- Haiku: Links `libroot` and `libpthread`.

Sources: [CMakeLists.txt:71-75](), [CMakeLists.txt:450-500]()

---

