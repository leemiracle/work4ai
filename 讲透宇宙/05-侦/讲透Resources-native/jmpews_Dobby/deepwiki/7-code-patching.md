<!-- source: DeepWiki mcp.deepwiki.com · repo jmpews/Dobby · page 7 Code Patching · fetched 2026-11-16 -->

# Code Patching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/mmap_file_util.h](common/mmap_file_util.h)
- [external/logging/logging.cc](external/logging/logging.cc)
- [external/logging/logging/logging.h](external/logging/logging/logging.h)
- [source/Backend/KernelMode/ExecMemory/clear-cache-tool-all.c](source/Backend/KernelMode/ExecMemory/clear-cache-tool-all.c)
- [source/Backend/KernelMode/ExecMemory/code-patch-tool-darwin.cc](source/Backend/KernelMode/ExecMemory/code-patch-tool-darwin.cc)
- [source/Backend/KernelMode/PlatformUtil/Darwin/ProcessRuntimeUtility.cc](source/Backend/KernelMode/PlatformUtil/Darwin/ProcessRuntimeUtility.cc)
- [source/Backend/KernelMode/UnifiedInterface/platform-darwin.cc](source/Backend/KernelMode/UnifiedInterface/platform-darwin.cc)
- [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc](source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc)
- [source/Backend/UserMode/ExecMemory/code-patch-tool-posix.cc](source/Backend/UserMode/ExecMemory/code-patch-tool-posix.cc)
- [source/Backend/UserMode/UnifiedInterface/platform-posix.cc](source/Backend/UserMode/UnifiedInterface/platform-posix.cc)
- [source/MemoryAllocator/CodeMemBuffer.h](source/MemoryAllocator/CodeMemBuffer.h)
- [source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_bridge_arm64.asm](source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_bridge_arm64.asm)
- [source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_trampoline_arm64.asm](source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_trampoline_arm64.asm)
- [source/core/arch/x64/registers-x64.h](source/core/arch/x64/registers-x64.h)

</details>



## Purpose and Scope

The Code Patching system in Dobby is a foundational component that enables the direct modification of executable code in memory at runtime. It handles the complex tasks of memory protection management and cache coherence across different platforms, providing a unified API for code modification. 

This document focuses specifically on the low-level code patching mechanism. For information about the higher-level hooking API that uses code patching internally, see [Function Hooking](#3). For instrumentation capabilities, see [DobbyInstrument](#3.2).

## System Architecture

Code patching in Dobby is implemented through platform-specific modules that abstract away the details of memory protection and cache coherence while exposing a common API through `DobbyCodePatch`.

### Code Patching System Architecture

```mermaid
graph TD
    A["DobbyCodePatch API<br>(dobby.h)"] --> B{"Platform Detection"}
    B -->|"Darwin (macOS/iOS)"| C["Darwin Code Patcher<br>(code-patch-tool-darwin.cc)"]
    B -->|"Linux/Android"| D["POSIX Code Patcher<br>(code-patch-tool-posix.cc)"]
    
    C --> E["Memory Page Management"]
    D --> E
    
    E --> F["Memory Protection<br>Management"]
    F --> G["Code Modification<br>(memcpy)"]
    G --> H["Cache Coherence<br>(ClearCache)"]
    
    H --> I["Result (0/-1)"]
```

Sources: [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc](), [source/Backend/UserMode/ExecMemory/code-patch-tool-posix.cc]()

## Core API

The primary interface for code patching is the `DobbyCodePatch` function:

```c
int DobbyCodePatch(void *address, uint8_t *buffer, uint32_t buffer_size);
```

Parameters:
- `address`: Target memory address to patch
- `buffer`: Buffer containing the new code
- `buffer_size`: Size of the buffer

Return value:
- `0`: Success
- `-1`: Failure

Sources: [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc:40-171](), [source/Backend/UserMode/ExecMemory/code-patch-tool-posix.cc:10-35]()

## Implementation Details

### Memory Page Management

Code patching operates at the memory page level, as memory protection is managed per page:

| Platform | Page Size Determination | Alignment Method | Implementation |
|----------|-------------------------|------------------|----------------|
| Darwin   | `PAGE_SIZE` macro | `ALIGN_FLOOR(address, page_size)` | [code-patch-tool-darwin.cc:46-47]() |
| POSIX    | `sysconf(_SC_PAGESIZE)` | `ALIGN_FLOOR(address, page_size)` | [code-patch-tool-posix.cc:12-14]() |

### Memory Page Alignment

```mermaid
graph LR
    A["Memory Address Space"] --> B["Page 1<br>(0x1000-0x1FFF)"]
    A --> C["Page 2<br>(0x2000-0x2FFF)"]
    A --> D["Page 3<br>(0x3000-0x3FFF)"]
    
    E["Patch Address<br>(0x1F80)"] --> B
    F["Patch Size<br>(0x100)"] --> G["Spans Pages 1-2"]
    
    G --> H["Split at Page Boundary"]
    H --> I["Patch 1<br>(0x1F80-0x1FFF)"]
    H --> J["Patch 2<br>(0x2000-0x2080)"]
```

Sources: [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc:46-47](), [source/Backend/UserMode/ExecMemory/code-patch-tool-posix.cc:12-14]()

### Cross-Page Patching

When a patch spans multiple memory pages, Dobby handles this by:

1. Detecting if the patch crosses a page boundary
2. Splitting the patch at the page boundary
3. Recursively applying each part with appropriate memory protection

### Cross-Page Patching Algorithm

```mermaid
flowchart TD
    A["DobbyCodePatch(addr, buf, size)"] --> B{"addr + size > page_end?"}
    B -->|"Yes (Cross-page)"| C["Calculate split point"]
    C --> D["buffer_size_a = page_end - addr"]
    D --> E["DobbyCodePatch(addr, buf, buffer_size_a)"]
    E --> F["addr_b = addr + buffer_size_a"]
    F --> G["buf_b = buf + buffer_size_a"]
    G --> H["size_b = size - buffer_size_a"]
    H --> I["DobbyCodePatch(addr_b, buf_b, size_b)"]
    I --> J["Return result"]
    
    B -->|"No (Single page)"| K["Proceed with patching"]
    K --> J
```

Sources: [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc:50-64]()

### Memory Protection Management

Memory protection must be modified to allow writing to executable code:

| Platform | Protection API | Typical Protection Sequence | Implementation |
|----------|---------------|--------------------------|----------------|
| Darwin   | `vm_protect` | 1. `VM_PROT_READ \| VM_PROT_WRITE \| VM_PROT_COPY`<br>2. `VM_PROT_READ \| VM_PROT_EXECUTE` | [code-patch-tool-darwin.cc:158-164]() |
| POSIX    | `mprotect`   | 1. `PROT_READ \| PROT_WRITE \| PROT_EXEC`<br>2. `PROT_READ \| PROT_EXEC` | [code-patch-tool-posix.cc:17-19, 26-29]() |

### Memory Protection Process

```mermaid
sequenceDiagram
    participant App as "Application"
    participant DCP as "DobbyCodePatch"
    participant MP as "Memory Protection"
    participant Mem as "Memory"
    
    App->>DCP: DobbyCodePatch(addr, buf, size)
    DCP->>MP: Change protection to allow writing
    MP-->>DCP: Protection changed
    DCP->>Mem: Write new code (memcpy)
    DCP->>MP: Restore original protection
    MP-->>DCP: Protection restored
    DCP->>DCP: Clear instruction cache
    DCP-->>App: Return success/failure
```

Sources: [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc:158-164](), [source/Backend/UserMode/ExecMemory/code-patch-tool-posix.cc:17-19, 26-29]()

## Platform-Specific Implementations

### Darwin (macOS/iOS)

The Darwin implementation includes several unique features:

1. Dynamic symbol resolution for `vm_protect`:
   - Looks up `vm_protect` symbol at runtime
   - Falls back to alternative locations if not found in primary location
   - Uses pointer authentication (PAC) for security

2. Memory remapping options:
   - Contains code for alternative memory remapping approaches (mostly commented out)
   - Includes handling for shared memory regions

3. Advanced error handling:
   - Uses `KERN_RETURN_ERROR` macro to check for Mach kernel errors
   - Provides detailed error information

Sources: [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc:149-156](), [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc:67-127]()

### POSIX (Linux/Android)

The POSIX implementation is more straightforward:

1. Uses standard `mprotect` system call
2. Handles cross-page patching by checking both start and end pages
3. Uses `ClearCache` for instruction cache coherence

Sources: [source/Backend/UserMode/ExecMemory/code-patch-tool-posix.cc:10-35]()

### Cache Coherence

After modifying executable code, the instruction cache must be invalidated:

```c
ClearCache(address, (void *)((addr_t)address + buffer_size));
```

The `ClearCache` implementation varies by architecture to provide the appropriate cache flush operations for:
- ARM/ARM64
- x86/x64

Sources: [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc:168](), [source/Backend/UserMode/ExecMemory/code-patch-tool-posix.cc:32](), [source/Backend/KernelMode/ExecMemory/clear-cache-tool-all.c]()

## Platform Comparison

| Feature | Darwin (macOS/iOS) | POSIX (Linux/Android) |
|---------|-------------------|----------------------|
| API | `vm_protect` | `mprotect` |
| Symbol Resolution | Dynamic with fallback | Not needed |
| Cross-Page Handling | Recursive splitting | Direct handling |
| Error Handling | Detailed Mach errors | Basic errno |
| Implementation Complexity | Higher (shared memory, remapping) | Lower |

Sources: [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc](), [source/Backend/UserMode/ExecMemory/code-patch-tool-posix.cc]()

## Integration with Dobby Systems

The code patching system is used by several other Dobby components:

### Code Patching Integration

```mermaid
graph TD
    A["DobbyHook<br>(Function Hooking)"] --> E["InterceptRouting"]
    B["DobbyInstrument<br>(Instrumentation)"] --> E
    
    E --> F["InlineHookRouting"]
    E --> G["InstrumentRouting"]
    
    F --> H["Code Patching<br>(DobbyCodePatch)"]
    G --> H
    
    H --> I["Memory Protection"]
    H --> J["Code Modification"]
    H --> K["Cache Coherence"]
```

Sources: System architecture diagrams provided in the context

## Related Systems

- [Function Hooking](#3): Higher-level API that uses code patching for hooking functions
- [Instruction Relocation](#5): System for relocating instructions during hooking
- [Trampoline System](#6): System for generating execution trampolines

---

