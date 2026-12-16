<!-- source: DeepWiki mcp.deepwiki.com · repo jmpews/Dobby · page 6 Trampoline System · fetched 2026-11-16 -->

# Trampoline System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [common/mmap_file_util.h](common/mmap_file_util.h)
- [external/logging/logging.cc](external/logging/logging.cc)
- [external/logging/logging/logging.h](external/logging/logging/logging.h)
- [include/dobby.h](include/dobby.h)
- [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc](source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc)
- [source/Backend/UserMode/UnifiedInterface/platform-posix.cc](source/Backend/UserMode/UnifiedInterface/platform-posix.cc)
- [source/InterceptRouting/NearBranchTrampoline/NearBranchTrampoline.h](source/InterceptRouting/NearBranchTrampoline/NearBranchTrampoline.h)
- [source/InterceptRouting/NearBranchTrampoline/near_trampoline_arm64.cc](source/InterceptRouting/NearBranchTrampoline/near_trampoline_arm64.cc)
- [source/MemoryAllocator/CodeMemBuffer.h](source/MemoryAllocator/CodeMemBuffer.h)
- [source/MemoryAllocator/NearMemoryAllocator.h](source/MemoryAllocator/NearMemoryAllocator.h)
- [source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_bridge_arm64.asm](source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_bridge_arm64.asm)
- [source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_trampoline_arm64.asm](source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_trampoline_arm64.asm)
- [source/TrampolineBridge/Trampoline/trampoline_arm64.cc](source/TrampolineBridge/Trampoline/trampoline_arm64.cc)
- [source/core/arch/x64/registers-x64.h](source/core/arch/x64/registers-x64.h)
- [source/dobby.cpp](source/dobby.cpp)

</details>



## Purpose and Overview

The Trampoline System in Dobby is a critical component responsible for redirecting execution flow from original functions to hook handlers. It creates specialized code sequences called trampolines that facilitate control transfer between different parts of code at runtime. This page details the design, implementation, and different types of trampolines used within Dobby's function hooking mechanism.

For information about how trampolines are used in the overall function hooking process, see [Function Hooking](#3).

Sources: [source/dobby.cpp:44-54](), [CMakeLists.txt:134-139]()

## Trampoline System Architecture

The following diagram illustrates the architecture of Dobby's Trampoline System and how it interacts with other components:

```mermaid
graph TD
    subgraph "Trampoline System"
        TB["TrampolineBridge"] --> NT["Normal Trampolines"]
        TB --> NBT["Near Branch Trampolines"]
        TB --> CTB["Closure Trampoline Bridge"]
        
        NT --> ARM_NT["ARM Implementation"]
        NT --> ARM64_NT["ARM64 Implementation"]
        NT --> X86_NT["X86 Implementation"]
        NT --> X64_NT["X64 Implementation"]
        
        NBT --> ARM64_NBT["ARM64 Implementation"]
        
        CTB --> ARM_CTB["ARM Implementation"]
        CTB --> ARM64_CTB["ARM64 Implementation"]
        CTB --> X86_CTB["X86 Implementation"]
        CTB --> X64_CTB["X64 Implementation"]
    end
    
    IR["InterceptRouting"] --> TB
    
    NA["NearMemoryAllocator"] --> NBT
    NA --> CTB
    
    subgraph "Main API"
        DH["DobbyHook()"]
        DI["DobbyInstrument()"]
    end
    
    DH --> IR
    DI --> IR
```

Sources: [CMakeLists.txt:132-159](), [source/dobby.cpp:39-43]()

## Trampoline Types

Dobby's Trampoline System implements three primary types of trampolines, each serving a specific purpose:

### 1. Normal Trampolines

Normal trampolines are the standard mechanism for redirecting execution flow. They are used when the target address is beyond the reach of a direct branch instruction.

```mermaid
sequenceDiagram
    participant OF as "Original Function"
    participant NT as "Normal Trampoline"
    participant HF as "Hook Function"
    
    OF->>NT: 1. Branch to trampoline
    Note over NT: 2. Load target address
    NT->>HF: 3. Branch to hook function
    Note over HF: 4. Execute hook
    HF->>OF: 5. Optional return to original function
```

For ARM64, normal trampolines use different instruction sequences based on the distance between the source and target:

- **ADRP+ADD+BR pattern**: Used when the target is within a ~4MB range
- **LDR+BR pattern**: Used for targets at any distance

Sources: [source/TrampolineBridge/Trampoline/trampoline_arm64.cc:15-46]()

### 2. Near Branch Trampolines

Near Branch Trampolines are an optimization used when the target address is within the range of a direct branch instruction. This reduces the overhead by using simpler, more efficient branch instructions.

```mermaid
sequenceDiagram
    participant OF as "Original Function"
    participant NBT as "Near Branch Trampoline"
    participant FT as "Forward Trampoline (if needed)"
    participant HF as "Hook Function"
    
    OF->>NBT: 1. Direct branch
    alt Target within direct branch range
        NBT->>HF: 2a. Direct branch to hook
    else Target beyond direct branch range
        NBT->>FT: 2b. Branch to forward trampoline
        FT->>HF: 3. Branch to hook function
    end
```

Near Branch Trampolines can be enabled or disabled through configuration options:

```
option(NearBranch "Enable near branch trampoline" ON)
```

Sources: [CMakeLists.txt:21](), [source/InterceptRouting/NearBranchTrampoline/near_trampoline_arm64.cc:22-79](), [source/InterceptRouting/NearBranchTrampoline/NearBranchTrampoline.h:9-13]()

### 3. Closure Trampolines

Closure Trampolines provide a mechanism to carry additional data with the trampoline. They are essential for implementing complex hooking scenarios where context information needs to be preserved.

```mermaid
sequenceDiagram
    participant OF as "Original Function"
    participant CT as "Closure Trampoline"
    participant CB as "Closure Bridge"
    participant BH as "Bridge Handler"
    participant HF as "Hook Function"
    
    OF->>CT: 1. Branch to trampoline
    CT->>CB: 2. Call closure bridge
    Note over CT,CB: 3. Save registers and context
    CB->>BH: 4. Call bridge handler with context
    BH->>HF: 5. Invoke hook function
    HF-->>OF: 6. Optional return to original
```

Closure trampolines implement sophisticated register saving and context preservation logic, allowing the hook function to safely access and modify the CPU state.

Sources: [source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_bridge_arm64.cc](), [source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_trampoline_arm64.asm:12-40]()

## Memory Management for Trampolines

A key challenge in implementing trampolines is allocating memory appropriately, especially for near branch trampolines that need to be within a certain range of the target function.

### Near Memory Allocation

Dobby uses the `NearMemoryAllocator` to allocate memory blocks close to target addresses, which is crucial for optimizing trampolines:

```mermaid
graph TD
    subgraph "NearMemoryAllocator"
        ANB["allocNearBlock()"]
        ANCB["allocNearCodeBlock()"]
        ANDB["allocNearDataBlock()"]
        
        ANCB --> ANB
        ANDB --> ANB
        
        ANB --> S1["Step 1: Search from existing allocators"]
        S1 --> S2["Step 2: Search from unused pages between regions"]
        S2 --> S3["Step 3: Search unused code gaps in regions"]
    end
    
    CACH["custom_alloc_near_code_handler"]
    NBT["Near Branch Trampoline"] --> ANCB
    CACH --> ANCB
```

The allocator employs a multi-step strategy to find suitable memory:
1. First, it tries to use existing allocated pages
2. If that fails, it searches for unused pages between memory regions
3. For code blocks, it may search for unused gaps within executable regions

Users can also register custom memory allocation callbacks for more control:

```c
void dobby_register_alloc_near_code_callback(dobby_alloc_near_code_callback_t handler);
```

Sources: [source/MemoryAllocator/NearMemoryAllocator.h:35-155](), [include/dobby.h:145-146]()

## Architecture-Specific Implementations

Dobby's Trampoline System supports multiple CPU architectures, with specific implementations for each:

| Architecture | Normal Trampoline | Near Branch Trampoline | Closure Trampoline |
|--------------|-------------------|------------------------|---------------------|
| ARM          | ✓                 | -                      | ✓                   |
| ARM64        | ✓                 | ✓                      | ✓                   |
| x86          | ✓                 | -                      | ✓                   |
| x64          | ✓                 | -                      | ✓                   |

### ARM64 Implementation Details

The ARM64 implementation uses different trampoline strategies based on the distance:

1. **Direct branch (B)**: Used when target is within ±128MB
2. **ADRP+ADD+BR**: Used when target is within ~4MB
3. **LDR+BR**: Used for any distance

The assembly code for ARM64 closure trampolines demonstrates the register-saving mechanism:

```
// Save floating-point registers (q0-q7)
sub sp, sp, #(8 * 16)
stp q6, q7, [sp, #(6 * 16)]
stp q4, q5, [sp, #(4 * 16)]
stp q2, q3, [sp, #(2 * 16)]
stp q0, q1, [sp, #(0 * 16)]

// Save general purpose registers (x1-x30)
sub sp, sp, #(30 * 8)
stp x29, x30, [sp, #(28 * 8)]
...
```

Sources: [source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_bridge_arm64.asm:12-89]()

## Integration with Hooking System

The Trampoline System integrates with Dobby's InterceptRouting system to implement the function hooking process:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant DH as "DobbyHook"
    participant IR as "InterceptRouting"
    participant TS as "Trampoline System"
    participant MM as "Memory Management"
    
    App->>DH: Call DobbyHook(target, hook, &original)
    DH->>IR: Create routing strategy
    IR->>MM: Allocate memory for trampoline
    MM-->>IR: Return allocated memory
    IR->>TS: Generate appropriate trampoline
    TS-->>IR: Return trampoline code
    IR->>DH: Apply trampoline to target function
    DH-->>App: Return success
```

When `DobbyHook` is called, the system:
1. Creates an intercept routing entry
2. Determines the appropriate trampoline type based on distance and configuration
3. Allocates memory for the trampoline using the near memory allocator
4. Generates the trampoline code
5. Patches the original function to redirect to the trampoline

Sources: [source/dobby.cpp:39-43](), [source/InterceptRouting/NearBranchTrampoline/near_trampoline_arm64.cc:51-79]()

## Configuration Options

Dobby provides configuration options related to the Trampoline System:

```cmake
option(NearBranch "Enable near branch trampoline" ON)
```

Users can control trampoline behavior through the public API:

```c
// Enable or disable near branch trampolines
void dobby_set_near_trampoline(bool enable);

// Register custom memory allocation for near code blocks
void dobby_register_alloc_near_code_callback(dobby_alloc_near_code_callback_t handler);

// Combined configuration function
void dobby_set_options(bool enable_near_trampoline, dobby_alloc_near_code_callback_t alloc_near_code_callback);
```

Sources: [CMakeLists.txt:21](), [include/dobby.h:142-148](), [source/dobby.cpp:40-43]()

## Trampoline Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: Generate trampoline code
    Created --> Applied: Apply to target function
    Applied --> Active: Hook is executed
    Active --> Removed: DobbyDestroy called
    Removed --> [*]
    
    note right of Created
        Memory allocated near target
        Appropriate trampoline generated
    end note
    
    note right of Applied
        Original function patched
        Execution redirected
    end note
    
    note right of Removed
        Original code restored
        Memory may be reused
    end note
```

Sources: [source/dobby.cpp:18-38](), [source/InterceptRouting/NearBranchTrampoline/near_trampoline_arm64.cc:22-79]()

## Summary

The Trampoline System is a core component of Dobby that enables function hooking by redirecting execution flow. It provides:

1. Different types of trampolines for various scenarios:
   - Normal trampolines for general purpose redirection
   - Near branch trampolines for optimized nearby branches
   - Closure trampolines for preserving context data

2. Sophisticated memory management to allocate memory near target functions

3. Architecture-specific implementations for ARM, ARM64, x86, and x64

4. Configuration options to control trampoline behavior

This system works closely with the InterceptRouting and MemoryAllocator components to implement Dobby's function hooking capabilities.

---

