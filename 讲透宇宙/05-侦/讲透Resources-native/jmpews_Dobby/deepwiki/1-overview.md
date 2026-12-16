<!-- source: DeepWiki mcp.deepwiki.com · repo jmpews/Dobby · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [include/dobby.h](include/dobby.h)
- [source/InterceptRouting/NearBranchTrampoline/NearBranchTrampoline.h](source/InterceptRouting/NearBranchTrampoline/NearBranchTrampoline.h)
- [source/InterceptRouting/NearBranchTrampoline/near_trampoline_arm64.cc](source/InterceptRouting/NearBranchTrampoline/near_trampoline_arm64.cc)
- [source/MemoryAllocator/NearMemoryAllocator.h](source/MemoryAllocator/NearMemoryAllocator.h)
- [source/TrampolineBridge/Trampoline/trampoline_arm64.cc](source/TrampolineBridge/Trampoline/trampoline_arm64.cc)
- [source/dobby.cpp](source/dobby.cpp)

</details>



Dobby is a lightweight, multi-platform, multi-architecture dynamic instrumentation framework designed for function hooking and code modification at runtime. This page provides a comprehensive overview of Dobby's architecture, capabilities, and key components.

## Introduction

Dobby enables developers to intercept function calls, instrument code, and modify memory at runtime across multiple platforms and CPU architectures. Its minimal and modular design makes it suitable for a wide range of applications, from debugging and reverse engineering to security research and performance analysis.

Key features include:
- Function hooking with `DobbyHook`
- Dynamic binary instrumentation with `DobbyInstrument`
- Memory code patching with `DobbyCodePatch`
- Symbol resolution with `DobbySymbolResolver`
- Support for multiple architectures (ARM, ARM64, x86, x64)
- Support for multiple platforms (Windows, macOS, iOS, Android, Linux)

Sources: [README.md:1-10](), [include/dobby.h:118-136](), [CMakeLists.txt:1-79]()

## Core Architecture

```mermaid
graph TD
    A["Public API (dobby.h)"] --> B["Core Hooking Engine"]
    B --> C["InterceptRouting"]
    C --> D["InlineHookRouting"]
    C --> E["InstrumentRouting"]
    
    B --> F["SymbolResolver"]
    F --> G["Mach-O Resolver"]
    F --> H["ELF Resolver"]
    F --> I["PE Resolver"]
    
    B --> J["InstructionRelocation"]
    J --> K["ARM/ARM64 Relocation"]
    J --> L["x86/x64 Relocation"]
    
    C --> M["TrampolineBridge"]
    M --> N["ClosureTrampolineBridge"]
    M --> O["NearBranchTrampoline"]
    
    B --> P["MemoryAllocator"]
    P --> Q["NearMemoryAllocator"]
    
    B --> S["Logging System"]
```

The Dobby framework consists of several key components that work together to provide function hooking and code instrumentation capabilities:

1. **Public API**: Defined in `dobby.h`, it exposes the main functions like `DobbyHook`, `DobbyInstrument`, and `DobbyCodePatch`.

2. **Core Hooking Engine**: Implements the public API by coordinating various subsystems.

3. **InterceptRouting**: Manages function interception strategies through two main routing types:
   - **InlineHookRouting**: For replacing function implementations
   - **InstrumentRouting**: For instrumenting code without replacing it

4. **TrampolineBridge**: Creates trampolines that redirect execution flow from the original function to the hook handler, with two types:
   - **ClosureTrampolineBridge**: Carries data with the trampolines
   - **NearBranchTrampoline**: Optimized trampolines for nearby targets

5. **InstructionRelocation**: Handles relocation of instructions for different architectures, preserving functionality when code is moved.

6. **SymbolResolver**: Provides symbol resolution across different executable formats (Mach-O, ELF, PE).

7. **MemoryAllocator**: Manages memory for code generation and execution, with specialized allocators for near-memory operations.

Sources: [source/dobby.cpp:1-18](), [include/dobby.h:1-117](), [source/InterceptRouting/NearBranchTrampoline/NearBranchTrampoline.h:1-13]()

## Function Hooking Process

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Dobby as "Dobby API"
    participant Hook as "Interceptor"
    participant Symbol as "SymbolResolver"
    participant Routing as "InterceptRouting"
    participant Tramp as "TrampolineBridge"
    participant Reloc as "InstructionRelocation"
    participant Mem as "MemoryAllocator"
    
    App->>Dobby: "DobbyHook(address, fake_func, &orig_func)"
    Dobby->>Symbol: "Resolve symbol (if needed)"
    Symbol-->>Dobby: "Return target address"
    Dobby->>Hook: "Create intercept entry"
    Hook->>Routing: "Create routing strategy"
    Routing->>Mem: "Allocate memory for trampoline"
    Mem-->>Routing: "Return allocated memory"
    Routing->>Tramp: "Generate trampoline"
    Tramp-->>Routing: "Return trampoline code"
    Routing->>Reloc: "Relocate original instructions"
    Reloc-->>Routing: "Return relocated code"
    Routing->>Hook: "Apply code patch to redirect to trampoline"
    Hook-->>Dobby: "Return success status"
    Dobby-->>App: "Return success status & original function ptr"
    App->>App: "Call function (redirected to fake_func)"
    App->>App: "fake_func can call orig_func if needed"
```

When `DobbyHook` is called to hook a function, the following process occurs:

1. The function address is resolved (if a symbol name is provided)
2. An intercept entry is created in the Interceptor
3. A routing strategy (typically InlineHookRouting) is created
4. Memory is allocated for the trampoline
5. The trampoline code is generated
6. Original instructions are relocated
7. A code patch is applied to redirect the function to the trampoline
8. A pointer to the original function is returned, accessible through the trampoline

When the hooked function is called, execution is redirected to the replacement function, which can optionally call the original function through the provided pointer.

Sources: [include/dobby.h:122-123](), [source/dobby.cpp:18-38]()

## Trampoline System

```mermaid
graph TD
    subgraph "Trampoline Types"
        A["TrampolineBridge"] --> B["Normal Trampolines"]
        A --> C["Near Branch Trampolines"]
        
        B --> D["ARM64_ADRP_ADD_BR"]
        B --> E["ARM64_LDR_BR"]
        
        C --> F["ARM64_B_XXX"]
        C --> G["ARM64_B_XXX_AND_FORWARD_TRAMP"]
    end
    
    subgraph "Generation Functions"
        H["GenerateNormalTrampolineBuffer"] --> D
        H --> E
        
        I["GenerateNearTrampolineBuffer"] --> F
        I --> G
        
        G --> J["GenerateFastForwardTrampoline"]
    end
```

Trampolines are small code snippets that redirect execution from the original function to the hook function. Dobby supports different types of trampolines:

1. **Normal Trampolines**: Used when the target is beyond the branch range
   - **ARM64_ADRP_ADD_BR**: Uses ADRP and ADD instructions for medium-range jumps
   - **ARM64_LDR_BR**: Uses LDR for longer-range jumps

2. **Near Branch Trampolines**: Optimized trampolines for nearby targets, enabled with `dobby_set_near_trampoline()`
   - **ARM64_B_XXX**: Direct branch when target is within range
   - **ARM64_B_XXX_AND_FORWARD_TRAMP**: Branch to a forward trampoline when target is out of direct range

The Near Branch Trampoline system is particularly important for optimizing performance on architectures with limited branch distances (e.g., ARM and ARM64). It can be enabled or disabled using the `dobby_set_near_trampoline()` function.

Sources: [source/InterceptRouting/NearBranchTrampoline/near_trampoline_arm64.cc:20-80](), [source/TrampolineBridge/Trampoline/trampoline_arm64.cc:15-45](), [source/InterceptRouting/NearBranchTrampoline/NearBranchTrampoline.h:9-13]()

## Memory Management

```mermaid
graph TD
    A["NearMemoryAllocator"] --> B["allocNearCodeBlock"]
    A --> C["allocNearDataBlock"]
    A --> D["allocNearBlock"]
    
    B --> E["custom_alloc_near_code_handler"]
    B --> D
    
    C --> D
    
    D --> F["Step 1: Search from existing allocators"]
    D --> G["Step 2: Search unused pages between regions"]
    D --> H["Step 3: Search unused code gaps in regions"]
    
    I["dobby_register_alloc_near_code_callback"] --> E
```

The memory management system in Dobby is crucial for allocating memory for trampolines and relocated instructions. The `NearMemoryAllocator` is designed to allocate memory close to the target address, which is important for optimizing trampolines, especially on architectures with limited branch distances.

The memory allocation process follows these steps:

1. First, it searches for memory from existing allocators
2. If not found, it searches for unused pages between memory regions
3. For code blocks, it can also search for unused code gaps within executable regions

The allocation strategy can be customized using `dobby_register_alloc_near_code_callback()`.

| Memory Block Type | Purpose | Function |
|------------------|---------|----------|
| Code Block | Used for trampolines and executable code | `allocNearCodeBlock()` |
| Data Block | Used for data storage | `allocNearDataBlock()` |

Sources: [source/MemoryAllocator/NearMemoryAllocator.h:36-155]()

## Cross-Platform Support

```mermaid
graph TD
    subgraph "Architecture Support"
        A1["ARM"]
        A2["ARM64"]
        A3["x86"]
        A4["x64"]
    end
    
    subgraph "Platform Support"
        P1["Darwin (macOS/iOS)"]
        P2["Android"]
        P3["Linux"]
        P4["Windows"]
    end
    
    subgraph "Implementation Files"
        I1["Platform-specific Runtime"]
        I2["Platform-specific Memory Management"]
        I3["Architecture-specific Instruction Relocation"]
        I4["Architecture-specific Trampolines"]
    end
    
    A1 --- I3
    A2 --- I3
    A3 --- I3
    A4 --- I3
    
    A1 --- I4
    A2 --- I4
    A3 --- I4
    A4 --- I4
    
    P1 --- I1
    P2 --- I1
    P3 --- I1
    P4 --- I1
    
    P1 --- I2
    P2 --- I2
    P3 --- I2
    P4 --- I2
```

Dobby is designed to work across multiple architectures and platforms. The framework includes platform-specific and architecture-specific implementations for each supported environment.

### Architecture Support
- **ARM**: 32-bit ARM architecture
- **ARM64**: 64-bit ARM architecture
- **x86**: 32-bit x86 architecture
- **x64**: 64-bit x86 architecture

### Platform Support
- **Darwin (macOS/iOS)**: Uses Mach-O symbol resolver and Darwin-specific memory management
- **Android/Linux**: Uses ELF symbol resolver and POSIX-based memory management
- **Windows**: Uses PE symbol resolver and Windows-specific memory management

The platform-specific implementation files are conditionally included based on the target platform and architecture during compilation.

Sources: [CMakeLists.txt:168-196]()

## Build Configuration Options

Dobby provides several build configuration options that can be enabled or disabled during compilation:

| Option | Description | Default |
|--------|-------------|---------|
| `DOBBY_DEBUG` | Enable debug logging | OFF |
| `NearBranch` | Enable near branch trampoline | ON |
| `FullFloatingPointRegisterPack` | Save and pack all floating-point registers | OFF |
| `Plugin.SymbolResolver` | Enable symbol resolver | ON |
| `Plugin.ImportTableReplace` | Enable import table replace | OFF |
| `Plugin.Android.BionicLinkerUtil` | Enable Android bionic linker util | OFF |
| `DOBBY_BUILD_EXAMPLE` | Build example | OFF |
| `DOBBY_BUILD_TEST` | Build test | OFF |

These options can be configured using CMake when building Dobby.

Sources: [CMakeLists.txt:17-34](), [CMakeLists.txt:69-79]()

## Conclusion

Dobby is a powerful and flexible framework for function hooking and code instrumentation. Its modular architecture, cross-platform support, and optimized trampolines make it suitable for a wide range of applications. For more detailed information about specific components, please refer to the corresponding wiki pages:

- For more information about the Core Architecture, see [Core Architecture](#2)
- For details on Function Hooking, see [Function Hooking](#3)
- For information about Symbol Resolution, see [Symbol Resolution](#4)
- For Instruction Relocation details, see [Instruction Relocation](#5)
- For more about the Trampoline System, see [Trampoline System](#6)

---

