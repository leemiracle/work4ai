<!-- source: DeepWiki mcp.deepwiki.com · repo jmpews/Dobby · page 3 Function Hooking · fetched 2026-11-16 -->

# Function Hooking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [CMakeLists.txt](CMakeLists.txt)
- [examples/socket_example.cc](examples/socket_example.cc)
- [include/dobby.h](include/dobby.h)
- [source/InterceptRouting/InlineHookRouting.h](source/InterceptRouting/InlineHookRouting.h)
- [source/InterceptRouting/InstrumentRouting.h](source/InterceptRouting/InstrumentRouting.h)
- [source/InterceptRouting/NearBranchTrampoline/NearBranchTrampoline.h](source/InterceptRouting/NearBranchTrampoline/NearBranchTrampoline.h)
- [source/InterceptRouting/NearBranchTrampoline/near_trampoline_arm64.cc](source/InterceptRouting/NearBranchTrampoline/near_trampoline_arm64.cc)
- [source/Interceptor.h](source/Interceptor.h)
- [source/MemoryAllocator/NearMemoryAllocator.h](source/MemoryAllocator/NearMemoryAllocator.h)
- [source/TrampolineBridge/ClosureTrampolineBridge/ClosureTrampoline.h](source/TrampolineBridge/ClosureTrampolineBridge/ClosureTrampoline.h)
- [source/TrampolineBridge/ClosureTrampolineBridge/common_bridge_handler.h](source/TrampolineBridge/ClosureTrampolineBridge/common_bridge_handler.h)
- [source/TrampolineBridge/Trampoline/trampoline_arm64.cc](source/TrampolineBridge/Trampoline/trampoline_arm64.cc)
- [source/dobby.cpp](source/dobby.cpp)
- [source/dobby/common.h](source/dobby/common.h)

</details>



Function hooking is a core capability of the Dobby framework that allows intercepting function calls at runtime by replacing the original function implementation with a custom one. This page describes the function hooking mechanism in Dobby, explaining both the public API and the underlying implementation.

For information about instruction instrumentation, see [Dynamic Binary Instruction Instrument](#3.2).

## Overview of Function Hooking

Function hooking in Dobby enables you to:

1. Intercept calls to a target function
2. Execute your custom code instead
3. Optionally call the original function from your hook
4. Maintain all of this transparently to the caller

This is accomplished through a technique called "inline hooking" where the beginning of the target function is replaced with code that redirects execution to your custom implementation.

```mermaid
graph TD
    subgraph "Before Hooking"
        A1["Caller"] -->|"call"| B1["Original Function"]
    end
    
    subgraph "After Hooking"
        A2["Caller"] -->|"call"| B2["Original Function\n(patched)"]
        B2 -->|"redirect"| C["Hook Function\n(fake_func)"]
        C -->|"optional call"| D["Relocated Original\n(orig_func)"]
    end
```

Sources: [include/dobby.h:121-122](), [source/InterceptRouting/InlineHookRouting.h:30-70]()

## API Usage

Dobby provides a simple API for function hooking via the `DobbyHook` function:

```c
int DobbyHook(void *address, void *fake_func, void **out_origin_func);
```

### Parameters

- `address`: The address of the function to hook
- `fake_func`: Your replacement function implementation
- `out_origin_func`: Optional pointer that will be set to the address of the relocated original function

### Return Value

- Returns `0` on success
- Returns `-1` on failure

### Example Usage

Dobby provides a convenient macro for hooking functions:

```c
install_hook_name(open, int, const char *pathname, int flags, mode_t mode) {
  // Your custom implementation
  printf("Opening file: %s\n", pathname);
  return orig_open(pathname, flags, mode); // Call original function
}

// Later in your code:
install_hook_open(dlsym(RTLD_DEFAULT, "open"));
```

Sources: [include/dobby.h:109-116](), [examples/socket_example.cc:53-62]()

## Hooking Process

When you call `DobbyHook`, the following sequence of operations occurs:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant DH as "DobbyHook"
    participant IC as "Interceptor"
    participant IHR as "InlineHookRouting"
    participant TB as "TrampolineBridge"
    participant IR as "InstructionRelocation"
    
    App->>DH: DobbyHook(address, fake_func, &orig_func)
    DH->>IC: Check if already hooked
    DH->>IC: Create new Entry
    DH->>IHR: Create InlineHookRouting
    IHR->>TB: GenerateTrampoline()
    TB-->>IHR: Return trampoline
    IHR->>IR: GenerateRelocatedCode()
    IR-->>IHR: Return relocated code
    IHR->>IHR: BackupOriginCode()
    IHR->>IHR: Active()
    DH->>App: Return success/failure
```

Sources: [source/InterceptRouting/InlineHookRouting.h:30-70](), [source/dobby.cpp:18-38]()

## Key Components

### 1. Interceptor

The `Interceptor` is a global manager that tracks all hooked functions. It maintains a list of `Entry` objects, each representing a hooked function.

```mermaid
classDiagram
    class Interceptor {
        -vector<Entry*> entries
        +find(addr_t)
        +remove(addr_t)
        +add(Entry*)
    }
    
    class Entry {
        +addr_t addr
        +addr_t fake_func_addr
        +MemBlock patched
        +MemBlock relocated
        +InterceptRouting* routing
        +backup_orig_code()
        +restore_orig_code()
    }
    
    Interceptor "1" --o "*" Entry
```

Sources: [source/Interceptor.h:10-100]()

### 2. InlineHookRouting

The `InlineHookRouting` class handles the process of redirecting execution from the original function to the hook function:

```mermaid
classDiagram
    class InterceptRouting {
        #Interceptor::Entry* entry
        +GenerateTrampoline()
        +GenerateRelocatedCode()
        +BackupOriginCode()
        +Active()
    }
    
    class InlineHookRouting {
        +addr_t fake_func
        +BuildRouting()
        +TrampolineTarget()
    }
    
    InterceptRouting <|-- InlineHookRouting
```

Sources: [source/InterceptRouting/InlineHookRouting.h:7-28]()

### 3. TrampolineBridge

The `TrampolineBridge` system creates trampolines that redirect execution flow from the original function to the hook handler. Different types of trampolines are used depending on the architecture and distance between functions.

Sources: [source/TrampolineBridge/Trampoline/trampoline_arm64.cc:15-45](), [source/InterceptRouting/NearBranchTrampoline/near_trampoline_arm64.cc:22-48]()

### 4. Memory Layout

To understand how function hooking works, it's helpful to visualize the memory layout before and after hooking:

```mermaid
graph TD
    subgraph "Memory Layout After Hooking"
        A["Original Function Address"] -->|"Contains"| B["Trampoline\n(Jump to Hook)"]
        C["Hook Function Address"] -->|"Contains"| D["Your Custom Code"]
        E["Relocated Code Address"] -->|"Contains"| F["Original Function\n(Relocated)"]
    end
```

Sources: [source/InterceptRouting/InlineHookRouting.h:19-27](), [source/MemoryAllocator/NearMemoryAllocator.h:47-62]()

## Near Branch Trampolines

Dobby supports an optimization called "near branch trampolines" which uses direct branch instructions when the hook function is within branch range of the original function. This can be enabled with:

```c
dobby_set_near_trampoline(true);
```

When near branch trampolines are enabled:
- For ARM64, direct `B` instructions are used when possible
- For x86/x64, relative jumps are used

This improves performance by reducing the number of instructions executed during the hook transfer.

Sources: [source/InterceptRouting/NearBranchTrampoline/NearBranchTrampoline.h:9-13](), [source/InterceptRouting/NearBranchTrampoline/near_trampoline_arm64.cc:51-79]()

## Removing Hooks

Hooks can be removed using the `DobbyDestroy` function:

```c
int DobbyDestroy(void *address);
```

This restores the original function code, allowing the function to execute normally again.

Sources: [include/dobby.h:130](), [source/dobby.cpp:18-38]()

## Platform Support

Dobby supports function hooking across multiple architectures and platforms:

| Architecture | Platforms               |
|--------------|-------------------------|
| ARM          | iOS, Android, Linux     |
| ARM64        | iOS, Android, Linux     |
| x86          | macOS, Windows, Linux   |
| x64          | macOS, Windows, Linux   |

Each architecture has specific implementations for trampolines and instruction relocation to ensure proper functioning.

Sources: [CMakeLists.txt:118-139]()

## Implementation Notes

### Instruction Relocation

When a function is hooked, the original instructions that were overwritten by the trampoline need to be relocated to a new memory location. This involves carefully adjusting any position-dependent instructions (like relative branches) to work correctly in the new location.

### Memory Allocation

The `NearMemoryAllocator` is responsible for allocating memory for trampolines and relocated code. It attempts to allocate memory close to the target address to enable efficient branching, especially for architectures with limited branch distances.

Sources: [source/MemoryAllocator/NearMemoryAllocator.h:41-150]()

### Register Context

During hooking, Dobby ensures that register context is properly preserved when transferring control between functions, preventing any corruption of program state.

Sources: [include/dobby.h:18-107]()

---

