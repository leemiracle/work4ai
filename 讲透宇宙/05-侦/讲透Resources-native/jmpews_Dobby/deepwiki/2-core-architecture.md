<!-- source: DeepWiki mcp.deepwiki.com · repo jmpews/Dobby · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [include/dobby.h](include/dobby.h)
- [source/InterceptRouting/NearBranchTrampoline/NearBranchTrampoline.h](source/InterceptRouting/NearBranchTrampoline/NearBranchTrampoline.h)
- [source/InterceptRouting/NearBranchTrampoline/near_trampoline_arm64.cc](source/InterceptRouting/NearBranchTrampoline/near_trampoline_arm64.cc)
- [source/MemoryAllocator/NearMemoryAllocator.h](source/MemoryAllocator/NearMemoryAllocator.h)
- [source/TrampolineBridge/Trampoline/trampoline_arm64.cc](source/TrampolineBridge/Trampoline/trampoline_arm64.cc)
- [source/dobby.cpp](source/dobby.cpp)

</details>



This document describes the foundational architecture of Dobby, focusing on the key components and their interactions that enable runtime code interception across multiple platforms and architectures. It explains how Dobby's core systems work together to provide function hooking capabilities.

For information on the specific hooking APIs, see [Function Hooking](#3).

## Architecture Overview

Dobby's architecture consists of several interconnected components that work together to provide dynamic code instrumentation capabilities. The framework is designed to be lightweight, efficient, and support multiple architectures (ARM, ARM64, x86, x64) and platforms (iOS/macOS, Android, Linux, Windows).

```mermaid
graph TD
    subgraph "Public API"
        API["dobby.h Interface"]
    end

    subgraph "Core Components"
        Interceptor["Interceptor Engine"]
        RoutingSystem["InterceptRouting System"]
        TrampolineSystem["TrampolineBridge System"]
        MemorySystem["Memory Management"]
        RelocationSystem["Instruction Relocation"]
    end

    subgraph "InterceptRouting Types"
        InlineHook["InlineHookRouting"]
        InstrumentRouting["InstrumentRouting"]
        NearBranch["NearBranchTrampoline"]
    end

    subgraph "Trampoline Types"
        ClosureBridge["ClosureTrampolineBridge"]
        NormalTrampoline["Normal Trampolines"]
    end

    API --> Interceptor
    Interceptor --> RoutingSystem
    RoutingSystem --> InlineHook
    RoutingSystem --> InstrumentRouting
    RoutingSystem --> NearBranch
    RoutingSystem --> TrampolineSystem
    TrampolineSystem --> ClosureBridge
    TrampolineSystem --> NormalTrampoline
    Interceptor --> MemorySystem
    Interceptor --> RelocationSystem
    MemorySystem --> NearMemory["NearMemoryAllocator"]
    RelocationSystem --> ArmRelocation["ARM/ARM64 Relocation"]
    RelocationSystem --> X86Relocation["x86/x64 Relocation"]
```

Sources: [include/dobby.h:119-128](), [source/dobby.cpp:1-53](), [CMakeLists.txt:126-139]()

## Key Components

### 1. Public API

The public API is defined in `dobby.h` and provides the main entry points for users to interact with Dobby:

- `DobbyHook`: Replaces a function implementation with a custom one
- `DobbyInstrument`: Adds instrumentation to a function
- `DobbyCodePatch`: Directly patches code in memory
- `DobbyDestroy`: Removes hooks and restores original code

```mermaid
classDiagram
    class "Public API" {
        DobbyHook(address, fake_func, out_origin_func)
        DobbyInstrument(address, pre_handler)
        DobbyCodePatch(address, buffer, buffer_size)
        DobbyDestroy(address)
        DobbySymbolResolver(image_name, symbol_name)
        dobby_set_near_trampoline(enable)
    }
```

Sources: [include/dobby.h:119-142]()

### 2. InterceptRouting System

The InterceptRouting system manages the strategies for intercepting and redirecting function calls. It consists of several components:

- **InlineHookRouting**: Replaces original function code with a jump to the replacement function
- **InstrumentRouting**: Adds instrumentation without replacing the function
- **NearBranchTrampoline**: An optimization that uses direct branch instructions when the target is nearby

The system determines which strategy to use based on the requested operation type and platform capabilities.

Sources: [source/InterceptRouting/NearBranchTrampoline/NearBranchTrampoline.h:1-13](), [CMakeLists.txt:126-132]()

### 3. TrampolineBridge System

The TrampolineBridge system creates the code bridges that redirect execution flow from the original function to the hook handler. It supports different types of trampolines:

- **Normal Trampolines**: Basic redirection mechanisms
- **Near Branch Trampolines**: Optimized trampolines for nearby targets
- **Closure Trampolines**: Trampolines that carry context data with them

```mermaid
graph TD
    subgraph "TrampolineBridge System"
        direction LR
        TrampolineCreation["Trampoline Creation"]
        NormalTramp["Normal Trampoline"]
        NearTramp["Near Branch Trampoline"]
        ClosureTramp["Closure Trampoline"]

        TrampolineCreation --> NormalTramp
        TrampolineCreation --> NearTramp
        TrampolineCreation --> ClosureTramp
    end

    subgraph "ARM64 Implementation"
        direction LR
        ADRP_ADD_BR["ADRP_ADD_BR Trampoline"]
        LDR_BR["LDR_BR Trampoline"]
        B_XXX["B_XXX Trampoline"]
        ForwardTramp["Forward Trampoline"]

        ADRP_ADD_BR --> |"Short Distance"| NormalTramp
        LDR_BR --> |"Long Distance"| NormalTramp
        B_XXX --> |"Very Short Distance"| NearTramp
        ForwardTramp --> |"Bridge"| NearTramp
    end
```

Sources: [source/TrampolineBridge/Trampoline/trampoline_arm64.cc:15-45](), [source/InterceptRouting/NearBranchTrampoline/near_trampoline_arm64.cc:22-79](), [CMakeLists.txt:134-157]()

### 4. Memory Management System

The Memory Management system handles allocation of executable memory for trampolines and relocated instructions:

- **NearMemoryAllocator**: Allocates memory close to the target address, which is crucial for optimizing trampolines, especially on architectures with limited branch distances (e.g., ARM)

The NearMemoryAllocator uses a three-step strategy to find suitable memory:
1. Search from existing allocators
2. Search for unused pages between memory regions
3. Search for unused code gaps within executable regions

```mermaid
flowchart TD
    subgraph "NearMemoryAllocator"
        allocNearCodeBlock["allocNearCodeBlock()"]
        allocNearDataBlock["allocNearDataBlock()"]
        allocNearBlock["allocNearBlock()"]
    end
    
    subgraph "Allocation Strategy"
        Step1["Step 1: Search existing allocators"]
        Step2["Step 2: Search unused pages between regions"]
        Step3["Step 3: Search unused code gaps"]
        
        Step1 --> |"Not Found"| Step2
        Step2 --> |"Not Found"| Step3
    end
    
    allocNearCodeBlock --> allocNearBlock
    allocNearDataBlock --> allocNearBlock
    allocNearBlock --> Step1
```

Sources: [source/MemoryAllocator/NearMemoryAllocator.h:41-149]()

### 5. Instruction Relocation System

The Instruction Relocation system is responsible for relocating instructions from their original location to a new location, adjusting any position-dependent instructions (like relative jumps):

- Handles architecture-specific instruction formats (ARM, ARM64, x86, x64)
- Preserves the functionality of relocated instructions
- Adapts PC-relative addressing in relocated code

Sources: [CMakeLists.txt:118-124]()

## Execution Flow

The following diagram illustrates the typical execution flow when hooking a function with Dobby:

```mermaid
sequenceDiagram
    participant App as Application
    participant API as Dobby API
    participant Interceptor as Interceptor
    participant Routing as InterceptRouting
    participant Memory as NearMemoryAllocator
    participant Trampoline as TrampolineBridge
    participant Relocation as InstructionRelocation

    App->>API: DobbyHook(target, replacement, &original)
    API->>Interceptor: Create intercept entry
    Interceptor->>Routing: Create routing strategy
    
    alt Near Branch Optimization
        Routing->>Memory: Allocate near memory
        Memory-->>Routing: Near memory block
        Routing->>Trampoline: Generate near branch trampoline
    else Normal Trampoline
        Routing->>Memory: Allocate memory
        Memory-->>Routing: Memory block
        Routing->>Trampoline: Generate normal trampoline
    end
    
    Trampoline-->>Routing: Return trampoline
    Routing->>Relocation: Relocate original instructions
    Relocation-->>Routing: Relocated instructions
    Routing->>Interceptor: Apply patch to redirect to trampoline
    Interceptor-->>API: Return success
    API-->>App: Return success & original function pointer
    
    App->>App: Call function (redirected to replacement)
```

Sources: [source/dobby.cpp:18-38]()

## Memory Architecture

Dobby's memory architecture focuses on managing code spaces efficiently across different platforms. The system allocates and manages several types of memory:

1. **Trampoline Memory**: For storing the redirection code
2. **Relocated Instruction Memory**: For storing relocated original instructions
3. **Bridge Handler Memory**: For the closure bridge handlers

For architectures with limited branch ranges, like ARM64, the near memory allocation is critical:

| Memory Type | Purpose | Allocation Strategy |
| ----------- | ------- | ------------------- |
| Trampoline Memory | Contains jump instructions to redirect to target function | Near memory for branch-limited architectures |
| Relocated Instructions | Contains copied and adjusted original instructions | Standard memory allocation |
| Closure Bridge | Contains context-aware trampolines | Standard memory allocation |

Sources: [source/MemoryAllocator/NearMemoryAllocator.h:41-149](), [source/InterceptRouting/NearBranchTrampoline/near_trampoline_arm64.cc:22-49]()

## Cross-Platform Implementation

Dobby supports multiple architectures and platforms through architecture-specific implementations of its core components:

```mermaid
graph TD
    subgraph "Core Components"
        CoreEngine["Core Engine"]
        TrampolineSystem["Trampoline System"]
        RelocationSystem["Instruction Relocation"]
    end
    
    subgraph "Architecture Support"
        ARM["ARM Implementation"]
        ARM64["ARM64 Implementation"]
        X86["x86 Implementation"]
        X64["x64 Implementation"]
    end
    
    subgraph "Platform Support"
        Darwin["Darwin (iOS/macOS)"]
        Android["Android/Linux"]
        Windows["Windows"]
    end
    
    CoreEngine --> TrampolineSystem
    CoreEngine --> RelocationSystem
    
    TrampolineSystem --> ARM
    TrampolineSystem --> ARM64
    TrampolineSystem --> X86
    TrampolineSystem --> X64
    
    RelocationSystem --> ARM
    RelocationSystem --> ARM64
    RelocationSystem --> X86
    RelocationSystem --> X64
    
    ARM --> Darwin
    ARM --> Android
    ARM64 --> Darwin
    ARM64 --> Android
    X86 --> Windows
    X86 --> Android
    X86 --> Darwin
    X64 --> Windows
    X64 --> Darwin
    X64 --> Android
```

The platform-specific code is organized to handle the unique requirements of each platform:

| Platform | Key Implementation Files |
| -------- | ------------------------ |
| Darwin (iOS/macOS) | Backend/UserMode/PlatformUtil/Darwin, Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc |
| Android/Linux | Backend/UserMode/PlatformUtil/Linux, Backend/UserMode/ExecMemory/code-patch-tool-posix.cc |
| Windows | Backend/UserMode/PlatformUtil/Windows, Backend/UserMode/ExecMemory/code-patch-tool-windows.cc |

Sources: [CMakeLists.txt:168-196]()

## Configuration Options

Dobby supports several configuration options that affect the core architecture:

- **Near Branch Trampoline**: Can be enabled/disabled (default: ON for x86/x64)
- **Debug Logging**: Enables detailed logging for troubleshooting
- **Full Floating-Point Register Pack**: For Arm64, enables access to q8-q31 registers

These options can be configured at build time via CMake or at runtime via API functions like `dobby_set_near_trampoline()`.

Sources: [CMakeLists.txt:19-23](), [source/InterceptRouting/NearBranchTrampoline/NearBranchTrampoline.h:9-13]()

---

