# Page: Overview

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

# Page: Core Architecture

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

# Page: InterceptRouting System

# InterceptRouting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/os_arch_features.h](common/os_arch_features.h)
- [source/InterceptRouting/RoutingPlugin.h](source/InterceptRouting/RoutingPlugin.h)
- [source/PlatformUnifiedInterface/platform.h](source/PlatformUnifiedInterface/platform.h)
- [source/core/assembler/assembler.h](source/core/assembler/assembler.h)
- [source/dobby/utility_macro.h](source/dobby/utility_macro.h)

</details>



## Purpose and Scope

The InterceptRouting system is a core component of the Dobby framework that manages the redirection of function calls. It serves as the architectural foundation for function interception, providing mechanisms to route execution flow from original functions to hook/replacement functions and back. This document explains the architecture, components, and workflow of the InterceptRouting system.

For information on memory management used by the InterceptRouting system, see [Memory Management](#2.2). For information on specific hooking methods that leverage the InterceptRouting system, see [Function Hooking](#3).

## Architecture Overview

The InterceptRouting system is designed to handle the complex task of intercepting function calls across different architectures and platforms. It provides routing strategies that determine how execution is redirected and interfaces with trampolines that perform the actual redirection.

```mermaid
graph TD
    subgraph "InterceptRouting System"
        A["InterceptRouting Interface"]
        B["InlineHookRouting"]
        C["InstrumentRouting"]
        D["RoutingPluginManager"]
        E["RoutingPluginInterface"]
        F["NearBranchTrampoline Plugin"]
    end

    subgraph "External Components"
        G["Core Hooking Engine"]
        H["TrampolineBridge"]
        I["InstructionRelocation"]
        J["MemoryAllocator"]
    end

    G -->|"creates"| A
    A -->|"implements"| B
    A -->|"implements"| C
    A -->|"uses"| D
    D -->|"manages"| E
    F -->|"implements"| E
    A -->|"uses"| H
    A -->|"uses"| I
    A -->|"uses"| J
```

Sources: [source/InterceptRouting/RoutingPlugin.h]()

## Core Components

### InterceptRouting Interface

The InterceptRouting interface defines the contract for all routing strategies. It encapsulates the common functionality needed for function interception:

- Preparing the interception
- Allocating memory for trampolines
- Relocating original instructions
- Applying code patches
- Managing execution flow between original and hook functions

### Routing Strategies

Dobby implements two primary routing strategies:

| Strategy | Purpose | Main Functionality |
|----------|---------|-------------------|
| InlineHookRouting | Replace function implementation | Redirects calls to the original function to a replacement function |
| InstrumentRouting | Add code before/after functions | Allows code execution before and after the original function without replacing it |

Sources: [source/InterceptRouting/RoutingPlugin.h]()

## Plugin Architecture

The InterceptRouting system uses a plugin architecture to support different routing implementations and optimizations.

```mermaid
classDiagram
    class RoutingPluginInterface {
        +char name_[256]
        +bool Prepare(InterceptRouting*)
        +bool Active(InterceptRouting*)
        +bool GenerateTrampolineBuffer(InterceptRouting*, addr_t src, addr_t dst)
    }
    
    class RoutingPluginManager {
        +static vector~RoutingPluginInterface*~ plugins
        +static RoutingPluginInterface* near_branch_trampoline
        +static registerPlugin(char*, RoutingPluginInterface*)
    }
    
    class NearBranchTrampoline {
        +Prepare()
        +Active()
        +GenerateTrampolineBuffer()
    }
    
    RoutingPluginManager -- RoutingPluginInterface : manages
    NearBranchTrampoline --|> RoutingPluginInterface : implements
```

Sources: [source/InterceptRouting/RoutingPlugin.h:6-15](), [source/InterceptRouting/RoutingPlugin.h:16-25]()

The `RoutingPluginInterface` defines three key methods that all plugins must implement:

1. `Prepare`: Performs necessary setup for the routing operation
2. `Active`: Activates the routing (applies patches, sets up trampolines)
3. `GenerateTrampolineBuffer`: Creates the trampoline code that redirects execution

The `RoutingPluginManager` maintains a registry of available plugins and provides access to them through a static interface.

## Routing Process Flow

The following diagram illustrates the process flow during a function hook operation:

```mermaid
sequenceDiagram
    participant A as "Core Hooking Engine"
    participant B as "InterceptRouting"
    participant C as "RoutingPlugin"
    participant D as "TrampolineBridge"
    participant E as "InstructionRelocation"
    participant F as "MemoryAllocator"
    
    A->>B: Create routing strategy
    B->>C: Prepare routing
    B->>F: Allocate memory for trampoline
    F-->>B: Return allocated memory
    B->>C: Generate trampoline buffer
    C->>D: Create trampoline
    D-->>C: Return trampoline code
    B->>E: Relocate original instructions
    E-->>B: Return relocated code
    B->>C: Activate routing
    C->>B: Apply code patch
    B-->>A: Return success status
```

Sources: [source/InterceptRouting/RoutingPlugin.h]()

## Optimization: Near Branch Trampoline

One of the key optimizations in Dobby's InterceptRouting system is the Near Branch Trampoline, which is used when the target function is within branch distance of the original function. This optimization improves performance by:

1. Reducing the number of instructions needed for redirection
2. Minimizing cache misses by keeping code close together
3. Using direct branch instructions instead of indirect jumps

The `RoutingPluginManager` maintains a special reference to the `near_branch_trampoline` plugin to facilitate this optimization.

```mermaid
graph TD
    subgraph "Without Near Branch Optimization"
        A1["Original Function"]
        B1["Indirect Jump Trampoline"]
        C1["Hook Function"]
        A1 -->|"1. Jump to trampoline"| B1
        B1 -->|"2. Load address"| B1
        B1 -->|"3. Indirect jump"| C1
    end
    
    subgraph "With Near Branch Optimization"
        A2["Original Function"]
        C2["Hook Function"]
        A2 -->|"1. Direct branch"| C2
    end
```

Sources: [source/InterceptRouting/RoutingPlugin.h:24]()

## Technical Implementation Details

The InterceptRouting system works closely with several other components in Dobby:

1. **Memory Management**: Uses `OSMemory` for allocating executable memory for trampolines.

2. **Instruction Relocation**: Works with the instruction relocation subsystem to move and adapt instructions from their original location.

3. **Architecture-Specific Code Generation**: Generates architecture-specific assembly code for trampolines using the `AssemblerBase` class.

```mermaid
graph TD
    subgraph "InterceptRouting Implementation"
        A["InterceptRouting"]
        B["Architecture-specific code"]
        C["Platform-specific code"]
    end
    
    subgraph "Supporting Components"
        D["AssemblerBase"]
        E["CodeMemBuffer"]
        F["OSMemory"]
        G["PseudoLabel"]
    end
    
    A -->|"uses"| B
    A -->|"uses"| C
    B -->|"uses"| D
    D -->|"manages"| E
    A -->|"allocates memory via"| F
    D -->|"uses"| G
```

Sources: [source/core/assembler/assembler.h:15-59](), [source/PlatformUnifiedInterface/platform.h:61-84]()

## Platform Considerations

The InterceptRouting system handles platform-specific aspects through its plugin architecture and by working with platform-abstraction layers:

1. **Memory Permissions**: Uses `OSMemory::SetPermission` to handle differences in memory protection across platforms.

2. **Instruction Set Differences**: Adapts to different instruction sets (ARM, ARM64, x86, x64) through specialized routing implementations.

3. **Platform-Specific Fixes**: Applies fixes for platform-specific issues, such as the ARM Thumb mode addressing through the `arm_thumb_fix_addr` function.

Sources: [common/os_arch_features.h:15-20](), [source/PlatformUnifiedInterface/platform.h]()

## Conclusion

The InterceptRouting system is a central component of Dobby's hooking architecture. It provides a flexible and extensible framework for redirecting function calls, supporting different hooking strategies through its routing implementations and plugin architecture. By working closely with other subsystems like instruction relocation, memory management, and assembly generation, it enables Dobby to provide efficient function hooking across multiple architectures and platforms.

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/hex_log.h](common/hex_log.h)
- [common/linear_allocator.h](common/linear_allocator.h)
- [common/pac_kit.h](common/pac_kit.h)
- [source/Backend/UserMode/MultiThreadSupport/ThreadSupport.h](source/Backend/UserMode/MultiThreadSupport/ThreadSupport.h)
- [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc](source/InstructionRelocation/arm64/InstructionRelocationARM64.cc)
- [source/InstructionRelocation/x86/InstructionRelocationX86.cc](source/InstructionRelocation/x86/InstructionRelocationX86.cc)
- [source/InstructionRelocation/x86/x86_insn_decode/x86_insn_decode.h](source/InstructionRelocation/x86/x86_insn_decode/x86_insn_decode.h)
- [source/InterceptRouting/InstrumentRouting/instrument_routing_handler.cpp](source/InterceptRouting/InstrumentRouting/instrument_routing_handler.cpp)
- [source/MemoryAllocator/MemoryAllocator.h](source/MemoryAllocator/MemoryAllocator.h)
- [source/TrampolineBridge/ClosureTrampolineBridge/arm64/ClosureTrampolineARM64.cc](source/TrampolineBridge/ClosureTrampolineBridge/arm64/ClosureTrampolineARM64.cc)
- [source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_bridge_arm64.cc](source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_bridge_arm64.cc)
- [tests/test_insn_relo_arm64.cpp](tests/test_insn_relo_arm64.cpp)

</details>



This page details how Dobby manages memory for code generation and execution. The memory management subsystem provides efficient allocation and organization of memory blocks for various operations including instruction relocation, trampoline creation, and code patching.

For information about the higher-level InterceptRouting system that uses these memory resources, see [InterceptRouting System](#2.1).

## Overview

Dobby's memory management system consists of several components that work together to provide efficient memory allocation for both executable code and data. The system handles the complexities of allocating memory with appropriate permissions (read, write, execute) across different platforms and architectures.

```mermaid
graph TD
    A["MemoryAllocator"] --> B["Code Memory Management"]
    A --> C["Data Memory Management"]
    
    B --> D["simple_linear_allocator_t<br>(for code pages)"]
    C --> E["simple_linear_allocator_t<br>(for data pages)"]
    
    B --> F["CodeMemBlock"]
    C --> G["DataMemBlock"]
    
    H["Core Components"] --> A
    H --> I["MemRange/MemBlock"]
    
    J["OSMemory"] --> A
    
    style A stroke-width:2px
    style H stroke-width:2px
```

The memory management system is used by multiple components in Dobby, including:

1. Instruction relocation for handling architecture-specific instruction movement
2. Trampoline generation for function interception
3. Code patching for runtime modifications

Sources: [source/MemoryAllocator/MemoryAllocator.h:61-104](), [common/linear_allocator.h:26-71](), [common/linear_allocator.h:73-269]()

## Memory Abstractions

### MemRange and MemBlock

At the core of Dobby's memory management are the `MemRange` and `MemBlock` abstractions:

```mermaid
classDiagram
    class MemRange {
        +addr_t start_
        +size_t size
        +addr_t start()
        +addr_t addr()
        +addr_t end()
        +void resize(size_t)
        +void reset(addr_t, size_t)
        +MemRange intersect(MemRange)
    }
    
    class MemBlock {
    }
    
    MemRange <|-- MemBlock
    
    class CodeMemBlock {
    }
    
    class DataMemBlock {
    }
    
    MemBlock <|-- CodeMemBlock
    MemBlock <|-- DataMemBlock
```

- `MemRange`: Represents a contiguous range of memory with a start address and size
- `MemBlock`: A thin wrapper around `MemRange` used for both code and data
- `CodeMemBlock`: Type alias for `MemBlock` used for executable code
- `DataMemBlock`: Type alias for `MemBlock` used for non-executable data

The `MemRange` provides utility methods for:
- Accessing the start and end addresses
- Resizing the range
- Finding intersections between ranges

Sources: [source/MemoryAllocator/MemoryAllocator.h:9-48](), [source/MemoryAllocator/MemoryAllocator.h:50-59]()

## Memory Allocators

Dobby uses two types of memory allocators to manage memory efficiently:

### SimpleLinearAllocator

The `simple_linear_allocator_t` is a basic bump allocator that manages memory in a linear fashion:

```mermaid
graph LR
    A["Buffer Start"] --> B["Used Memory"]
    B --> C["Cursor<br>(Next Allocation)"]
    C --> D["Free Memory"]
    E["Buffer End"]
    
    A ---|"buffer"| B
    D ---|"capacity - size"| E
```

Key features:
- Very simple allocation mechanism (bump pointer)
- No support for freeing individual allocations
- Minimal overhead for allocation

Usage example in code:
```
// Allocate memory
uint8_t *result = allocator->alloc(size);

// Alignment can be specified
uint8_t *aligned_result = allocator->alloc(size, 16);
```

Sources: [common/linear_allocator.h:26-71]()

### LinearAllocator

The `linear_allocator_t` is a more sophisticated allocator that supports both allocation and freeing:

```mermaid
graph TD
    A["Buffer"] --> B["Block 1<br>(Used)"]
    A --> C["Block 2<br>(Free)"]
    A --> D["Block 3<br>(Used)"]
    A --> E["Block 4<br>(Free)"]
    
    B -->|"mem_block_t<br>magic: USED"| F["Data"]
    C -->|"mem_block_t<br>magic: FREE"| G["Free Space"]
    D -->|"mem_block_t<br>magic: USED"| H["Data"]
    E -->|"mem_block_t<br>magic: FREE"| I["Free Space"]
```

Key features:
- Maintains blocks with used/free status
- Supports freeing individual allocations
- Merges adjacent free blocks to prevent fragmentation
- Uses magic values to distinguish between used and free blocks
- Can split large free blocks to accommodate smaller allocations

Key methods:
- `alloc`: Allocates memory from the first suitable free block
- `free`: Marks a block as free and attempts to merge it with adjacent free blocks
- `try_merge_free_blocks`: Consolidates adjacent free blocks to reduce fragmentation

Sources: [common/linear_allocator.h:73-269]()

## Memory Allocator Implementation

The `MemoryAllocator` class is the main entry point for memory management in Dobby:

```mermaid
classDiagram
    class MemoryAllocator {
        +vector~simple_linear_allocator_t*~ code_page_allocators
        +vector~simple_linear_allocator_t*~ data_page_allocators
        +MemoryAllocator* Shared()
        +MemBlock allocMemBlock(size_t, bool)
        +MemBlock allocExecBlock(size_t)
        +MemBlock allocDataBlock(size_t)
    }
```

Key features:
- Manages separate allocators for code and data memory
- Provides a singleton instance via `Shared()`
- Allocates new pages when existing allocators are full
- Sets appropriate permissions for code (read+execute) and data (read+write) memory

Memory allocation process:
1. When `allocMemBlock` is called, it tries to allocate from existing allocators
2. If all allocators are full, it creates a new page with appropriate permissions
3. Returns a `MemBlock` representing the allocated memory

Sources: [source/MemoryAllocator/MemoryAllocator.h:61-109]()

## Code vs Data Memory Management

Dobby distinguishes between code memory (executable) and data memory (non-executable):

| Memory Type | Permission | Purpose | Allocation Method |
|-------------|------------|---------|------------------|
| Code Memory | Read + Execute | Store executable code (trampolines, relocated instructions) | `allocExecBlock()` |
| Data Memory | Read + Write | Store non-executable data (e.g., pointers, configuration) | `allocDataBlock()` |

This separation is critical for security, as it follows the principle of W^X (Write XOR Execute), where memory is either writable or executable, but never both simultaneously.

Sources: [source/MemoryAllocator/MemoryAllocator.h:97-103]()

## Memory Management in Instruction Relocation

Instruction relocation is a key use case for memory management in Dobby. When hooking functions, instructions need to be relocated from their original location to a new memory area:

```mermaid
sequenceDiagram
    participant Hook as InterceptRouting
    participant Reloc as InstructionRelocation
    participant MemAlloc as MemoryAllocator
    
    Hook->>MemAlloc: allocExecBlock(size)
    MemAlloc-->>Hook: origin (CodeMemBlock)
    Hook->>MemAlloc: allocExecBlock(size)
    MemAlloc-->>Hook: relocated (CodeMemBlock)
    Hook->>Reloc: GenRelocateCode(buffer, origin, relocated, branch)
    Reloc->>Reloc: Create relo_ctx_t
    Reloc->>Reloc: Relocate instructions
    Reloc-->>Hook: Return relocated code
```

The instruction relocation system:
1. Creates memory blocks for both original and relocated instructions
2. Uses architecture-specific logic to relocate instructions
3. Handles special cases like branches, jumps, and position-dependent instructions

Sources: [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:110-344](), [source/InstructionRelocation/x86/InstructionRelocationX86.cc:16-78]()

## Memory Management in Trampoline Creation

Trampolines are small code segments that redirect execution flow. They are a critical component of Dobby's function hooking mechanism:

```mermaid
graph TD
    A["Function Call"] --> B["Original Function<br>(Patched with Jump)"]
    B -->|"Jump"| C["Trampoline<br>(Allocated by MemoryAllocator)"]
    C -->|"Execute Hook"| D["Hook Function"]
    D -->|"Optional Return"| E["Relocated Original Code<br>(Allocated by MemoryAllocator)"]
    E --> F["Return to Caller"]
```

When creating trampolines:
1. Memory is allocated using `allocExecBlock`
2. The trampoline code is generated and written to the allocated memory
3. The memory block is returned as a `CodeMemBlock`

Example from the closure trampoline generation:
```
auto tramp_block = gMemoryAllocator.allocExecBlock(tramp_size);
DobbyCodePatch((void *)tramp_block.addr(), tramp_buf, tramp_size);
```

Sources: [source/TrampolineBridge/ClosureTrampolineBridge/arm64/ClosureTrampolineARM64.cc:15-77](), [source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_bridge_arm64.cc:16-150]()

## Platform-Specific Memory Considerations

Dobby includes platform-specific memory management features to handle the unique requirements of different architectures:

### ARM64e Pointer Authentication

On ARM64e platforms, Dobby handles pointer authentication for secure memory operations:

```mermaid
graph TD
    A["Function Pointer"] -->|"pac_strip"| B["Stripped Pointer"]
    B --> C["Memory Operation"]
    C -->|"pac_sign"| D["Re-signed Pointer"]
```

The pointer authentication helpers (`pac_strip`, `pac_sign`) handle the stripping and signing of pointers, which is essential for security on ARM64e devices.

Sources: [common/pac_kit.h:11-45]()

### Memory Protection

Dobby sets appropriate memory protections based on the type of memory:
- Code memory: `kReadExecute` (readable and executable)
- Data memory: `kReadWrite` (readable and writable)

This is handled by the `OSMemory::SetPermission` function when allocating new memory pages.

Sources: [source/MemoryAllocator/MemoryAllocator.h:84]()

## Memory Management Challenges and Solutions

### Near Memory Allocation

Some architectures have constraints on branch distances (e.g., in ARM, some branch instructions can only reach ±128MB). To address this, Dobby includes code to allocate memory near the target address when necessary:

```
// When allocating code blocks, it's sometimes important to allocate them near
// the target function to ensure branch instructions can reach the target
MemBlock allocMemBlock = gMemoryAllocator.allocMemBlock(size, true);
```

### Memory Fragmentation

The `linear_allocator_t` includes mechanisms to handle memory fragmentation:
- Merging adjacent free blocks when memory is freed
- Splitting large free blocks to fit smaller allocations
- Tracking block usage with magic values

This helps ensure efficient memory usage over time.

Sources: [common/linear_allocator.h:114-152]()

## Conclusion

Dobby's memory management system provides a flexible and efficient foundation for code manipulation across different platforms and architectures. By separating code and data memory, handling platform-specific requirements, and providing different allocation strategies, it enables the core functionality of function hooking and code instrumentation that makes Dobby a powerful dynamic instrumentation framework.

---

# Page: Function Hooking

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

# Page: DobbyHook

# DobbyHook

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



DobbyHook is the primary function hooking API provided by Dobby, a lightweight, multi-platform function hooking framework. It allows you to replace target function implementations at runtime by redirecting execution flow from the original function to your replacement function.

For code instrumentation rather than full function replacement, see [DobbyInstrument](#3.2).

## Overview

The `DobbyHook` function enables runtime function hooking by:
1. Patching the prologue of the target function with a jump instruction to a trampoline
2. Setting up a trampoline system that redirects execution to the replacement function
3. Providing a way to call the original function from your replacement

```mermaid
flowchart TB
    subgraph "DobbyHook Function Flow"
        A["DobbyHook(address, fake_func, &orig_func)"] --> B["Create Interceptor Entry"]
        B --> C["Build Inline Hook Routing"]
        C --> D["Generate Trampoline"]
        D --> E["Generate Relocated Code"]
        E --> F["Backup Original Code"]
        F --> G["Patch Original Function"]
        G --> H["Return Original Function Pointer"]
    end
```

Sources: [include/dobby.h:122-122](), [source/InterceptRouting/InlineHookRouting.h:30-70]()

## Function Signature

```c
int DobbyHook(void *address, void *fake_func, void **out_origin_func);
```

| Parameter | Description |
|-----------|-------------|
| `address` | Address of the target function to hook |
| `fake_func` | Address of the replacement function |
| `out_origin_func` | Pointer to store the address of a trampoline to the original function |
| **Return** | `0` on success, `-1` on failure |

Sources: [include/dobby.h:122-122](), [source/InterceptRouting/InlineHookRouting.h:30-70]()

## How DobbyHook Works

```mermaid
sequenceDiagram
    participant App as "Application"
    participant DH as "DobbyHook"
    participant IC as "Interceptor"
    participant IHR as "InlineHookRouting"
    participant TR as "Trampoline"
    participant IR as "InstructionRelocation"
    participant CP as "CodePatch"

    App->>DH: DobbyHook(target, replacement, &original)
    DH->>DH: Check if address is valid
    DH->>DH: Apply platform-specific fixes
    DH->>IC: Check if already hooked
    DH->>IC: Create new entry
    DH->>IHR: Create InlineHookRouting
    IHR->>TR: GenerateTrampoline()
    TR-->>IHR: Return trampoline
    IHR->>IR: GenerateRelocatedCode()
    IR-->>IHR: Return relocated code
    IHR->>IHR: BackupOriginCode()
    IHR->>CP: Apply code patch at target
    DH->>App: Return original function pointer
```

Sources: [source/InterceptRouting/InlineHookRouting.h:30-70](), [source/Interceptor.h:10-94]()

### Step 1: Initialization and Validation

When `DobbyHook` is called, it first validates the input parameters and performs platform-specific adjustments:

```c
if (!address) {
  ERROR_LOG("address is 0x0");
  return -1;
}

features::apple::arm64e_pac_strip(address);
features::apple::arm64e_pac_strip(fake_func);
features::android::make_memory_readable(address, 4);
```

This ensures the target address exists and is properly prepared for hooking, handling platform-specific details like ARM64E Pointer Authentication Codes (PAC).

Sources: [source/InterceptRouting/InlineHookRouting.h:32-40]()

### Step 2: Create Interceptor Entry

Next, DobbyHook checks if the target function is already hooked and creates a new interceptor entry if not:

```c
auto entry = gInterceptor.find((addr_t)address);
if (entry) {
  ERROR_LOG("%p already been hooked.", address);
  return -1;
}

entry = new Interceptor::Entry((addr_t)address);
entry->fake_func_addr = (addr_t)fake_func;
```

Each entry in the interceptor tracks information about a hook, including the target address, replacement function, and routing information.

Sources: [source/InterceptRouting/InlineHookRouting.h:43-51](), [source/Interceptor.h:12-57]()

### Step 3: Build and Activate Routing

The core of hooking happens in the `InlineHookRouting` class:

```c
auto routing = new InlineHookRouting(entry, (addr_t)fake_func);
routing->BuildRouting();
routing->Active();
entry->routing = routing;
```

The routing object is responsible for:
1. Generating a trampoline
2. Relocating necessary instructions
3. Backing up the original code
4. Patching the target function

Sources: [source/InterceptRouting/InlineHookRouting.h:52-56](), [source/InterceptRouting/InlineHookRouting.h:7-28]()

### Step 4: Set Up Original Function Access

Finally, DobbyHook provides a way to call the original function through the `out_origin_func` parameter:

```c
if (out_origin_func) {
  *out_origin_func = (void *)entry->relocated.addr();
}
features::apple::arm64e_pac_strip_and_sign(*out_origin_func);
```

This address points to a relocated copy of the original function that can be called from the replacement function.

Sources: [source/InterceptRouting/InlineHookRouting.h:62-65]()

## Memory Architecture of a Hook

```mermaid
graph TB
    subgraph "Original Memory"
        A["Original Function"]
    end
    
    subgraph "After Hooking"
        B["Original Function (Patched)<br>Jump to Trampoline"]
        C["Trampoline<br>Jump to Replacement"]
        D["Relocated Original Code<br>(accessible via orig_func)"]
        E["Replacement Function"]
        
        B -->|"Jump"| C
        C -->|"Jump"| E
        E -->|"Call if needed"| D
        D -->|"Return to"| E
    end
```

Sources: [source/InterceptRouting/InlineHookRouting.h:19-28](), [source/TrampolineBridge/Trampoline/trampoline_arm64.cc:15-45]()

## Architecture-Specific Considerations

DobbyHook uses different strategies for different CPU architectures to optimize the hooking process:

### Near Branch Trampolines

For architectures like ARM64 and x86_64, Dobby can use near branch trampolines when the replacement function is within a specific range from the target function:

```mermaid
flowchart TD
    subgraph "Trampoline Selection"
        A["Is target within branch range?"]
        A -->|"Yes"| B["Use direct branch trampoline<br>(smaller, faster)"]
        A -->|"No"| C["Use indirect jump trampoline<br>(using register or memory)"]
    end
```

The near branch optimization can be enabled with:

```c
dobby_set_near_trampoline(true);
```

Sources: [source/InterceptRouting/NearBranchTrampoline/NearBranchTrampoline.h:9-13](), [source/InterceptRouting/NearBranchTrampoline/near_trampoline_arm64.cc:20-79]()

### Architecture-Specific Trampolines

Dobby implements different trampoline techniques for different architectures:

| Architecture | Trampoline Types |
|--------------|------------------|
| ARM64 | `TRAMPOLINE_ARM64_ADRP_ADD_BR`, `TRAMPOLINE_ARM64_LDR_BR`, `TRAMPOLINE_ARM64_B_XXX` |
| ARM | ARM instruction relocation with Thumb mode support |
| x86/x64 | Indirect jumps using registers or memory |

Sources: [source/TrampolineBridge/Trampoline/trampoline_arm64.cc:15-45](), [CMakeLists.txt:135-139]()

## Usage Example

Here's how to use DobbyHook to hook a function:

```c
// Target function to hook
int original_function(int x, int y) {
    return x + y;
}

// Replacement function
int replacement_function(int x, int y) {
    printf("Called with %d and %d\n", x, y);
    // Call the original function
    return original_function_ptr(x, y);
}

// Function pointer to store the original function trampoline
int (*original_function_ptr)(int, int);

// Hook the function
DobbyHook((void *)original_function, 
          (void *)replacement_function, 
          (void **)&original_function_ptr);
```

Dobby also provides a convenience macro for hooking:

```c
install_hook_name(original_function, int, int x, int y) {
    printf("Called with %d and %d\n", x, y);
    return orig_original_function(x, y);
}
```

Sources: [include/dobby.h:109-116](), [examples/socket_example.cc:53-62]()

## Integration with Interceptor System

DobbyHook integrates with Dobby's Interceptor system, which maintains a global registry of hooks:

```mermaid
graph TD
    subgraph "Hook Management"
        A["DobbyHook API"] -->|"Creates"| B["Interceptor::Entry"]
        B -->|"Stored in"| C["gInterceptor"]
        C -->|"Manages"| D["Multiple Hook Entries"]
        
        E["DobbyDestroy API"] -->|"Removes from"| C
    end
```

This integration allows for:
- Managing multiple hooks simultaneously
- Undoing hooks when needed with `DobbyDestroy`
- Preventing duplicate hooks on the same function

Sources: [source/Interceptor.h:10-94](), [source/dobby.cpp:18-38]()

## Limitations and Considerations

When using DobbyHook, be aware of these limitations:

1. **Minimum Function Size**: The target function must be large enough to be patched (typically at least 4-8 bytes)
2. **Concurrency**: Hooking is not thread-safe by default; ensure proper synchronization
3. **Hot Functions**: Hooking frequently called functions can impact performance
4. **Self-Modifying Code**: DobbyHook may not work correctly with self-modifying code
5. **Nested Hooks**: Hooking an already hooked function is not supported

Sources: [source/InterceptRouting/InlineHookRouting.h:43-46]()

---

# Page: DobbyInstrument

# DobbyInstrument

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



DobbyInstrument is a core function within the Dobby framework that enables dynamic binary instrumentation without modifying the original function's behavior. Unlike [DobbyHook](#3.1), which replaces a function's implementation entirely, DobbyInstrument allows developers to inject callbacks that execute before the original function, providing a way to monitor, trace, or analyze function execution without altering the program's logic.

## API Overview

The DobbyInstrument functionality is exposed through a simple C API defined in the Dobby header file:

```c
int DobbyInstrument(void *address, dobby_instrument_callback_t pre_handler);
```

Where:
- `address`: The memory address of the function to instrument
- `pre_handler`: A callback function that will be invoked before the original function executes

The callback function must conform to this type signature:

```c
typedef void (*dobby_instrument_callback_t)(void *address, DobbyRegisterContext *ctx);
```

Where:
- `address`: The address of the instrumented function
- `ctx`: A register context structure containing CPU registers at the point of instrumentation

Sources: [include/dobby.h:125-127]()

## Architecture and Workflow

### Instrumentation Flow

DobbyInstrument follows a specific workflow to inject instrumentation code into a running program:

```mermaid
flowchart TD
    A["Application Code"] --> B["Call DobbyInstrument(address, pre_handler)"]
    B --> C["Create Interceptor Entry"]
    C --> D["Create InstrumentRouting Object"]
    D --> E["Generate Instrument Closure Trampoline"]
    E --> F["Generate Trampoline at Target Address"]
    F --> G["Generate Relocated Code"]
    G --> H["Backup Original Code"]
    H --> I["Apply Code Patch"]
    I --> J["Return to Application"]
    
    K["Later: Call to instrumented function"] --> L["Jump to Trampoline"]
    L --> M["Execute Closure Trampoline"]
    M --> N["Call pre_handler Callback"]
    N --> O["Continue with Original Function"]
```

Sources: [source/InterceptRouting/InstrumentRouting.h:29-40](), [source/InterceptRouting/InstrumentRouting.h:42-76]()

### Technical Components

The instrumentation system consists of several interconnected components:

```mermaid
classDiagram
    class DobbyInstrument {
        <<function>>
        +int(void* address, dobby_instrument_callback_t pre_handler)
    }
    
    class InstrumentRouting {
        <<class>>
        -ClosureTrampoline* instrument_tramp
        +BuildRouting()
        +GenerateInstrumentClosureTrampoline()
        +TrampolineTarget()
    }
    
    class InterceptRouting {
        <<abstract class>>
        #Interceptor::Entry* entry
        #GenerateTrampoline()
        #GenerateRelocatedCode()
        #BackupOriginCode()
        #Active()
    }
    
    class ClosureTrampoline {
        <<class>>
        -void* carry_data
        -void* carry_handler
    }
    
    class Interceptor {
        <<class>>
        +Entry* find(addr_t)
        +void add(Entry*)
    }
    
    class InterceptorEntry {
        <<class>>
        +addr_t addr
        +dobby_instrument_callback_t pre_handler
        +InterceptRouting* routing
    }
    
    DobbyInstrument --> Interceptor: creates entry
    DobbyInstrument --> InstrumentRouting: creates
    InstrumentRouting --|> InterceptRouting: extends
    InstrumentRouting --> ClosureTrampoline: creates
    Interceptor --> InterceptorEntry: contains
    InterceptorEntry --> InterceptRouting: references
```

Sources: [source/InterceptRouting/InstrumentRouting.h:7-40](), [source/Interceptor.h:10-94]()

## Implementation Details

### Interceptor Entry Creation

When DobbyInstrument is called, it first creates an entry in the global Interceptor to track the instrumentation:

```cpp
entry = new Interceptor::Entry((addr_t)address);
entry->pre_handler = pre_handler;
```

This entry stores the address, the pre-handler callback, and later the routing object.

Sources: [source/InterceptRouting/InstrumentRouting.h:60-61]()

### Instrument Routing

The `InstrumentRouting` class handles the redirection of execution flow:

```cpp
auto routing = new InstrumentRouting(entry, pre_handler);
routing->BuildRouting();
routing->Active();
entry->routing = routing;
```

The `BuildRouting()` method performs several critical tasks:
1. Generates an instrument closure trampoline
2. Generates a trampoline at the target address
3. Generates relocated code for the original function
4. Backs up the original code for later restoration

Sources: [source/InterceptRouting/InstrumentRouting.h:63-66](), [source/InterceptRouting/InstrumentRouting.h:29-39]()

### Closure Trampoline Generation

A key component is the ClosureTrampoline, which carries both data (the Interceptor entry) and a handler (the dispatcher function):

```cpp
ClosureTrampoline *GenerateInstrumentClosureTrampoline(Interceptor::Entry *entry) {
  auto handler = (void *)instrument_routing_dispatch;
  features::apple::arm64e_pac_strip(handler);
  return GenerateClosureTrampoline(entry, handler);
}
```

This trampoline serves as a bridge between the original function and the instrumentation code.

Sources: [source/TrampolineBridge/ClosureTrampolineBridge/ClosureTrampoline.h:19-23]()

### Instrumentation Dispatch

When the instrumented function is called, execution flow follows this path:

```mermaid
sequenceDiagram
    participant App as Application
    participant Target as Target Function
    participant Tramp as Trampoline
    participant Closure as Closure Trampoline
    participant Bridge as Closure Bridge
    participant Dispatch as instrument_routing_dispatch
    participant Handler as Pre-Handler Callback
    participant Original as Original Code (Relocated)
    
    App->>Target: Call function
    Target->>Tramp: Jump to trampoline (injected)
    Tramp->>Closure: Jump to closure trampoline
    Closure->>Bridge: Call closure bridge
    Bridge->>Dispatch: Call instrument_routing_dispatch
    Dispatch->>Handler: Call pre_handler(address, ctx)
    Handler-->>Dispatch: Return
    Dispatch->>Original: Continue with original code
    Original-->>App: Return to caller
```

The `instrument_routing_dispatch` function is responsible for calling the pre-handler and then continuing execution of the original function.

Sources: [source/InterceptRouting/InstrumentRouting/instrument_routing_handler.cpp]() (inferred from context), [source/TrampolineBridge/ClosureTrampolineBridge/common_bridge_handler.h:16-21]()

## Register Context

DobbyInstrument provides a platform-specific register context to the pre-handler callback, allowing access to CPU registers at the point of instrumentation:

| Architecture | Register Context Structure | Notable Registers |
|--------------|---------------------------|-------------------|
| ARM          | `DobbyRegisterContext`    | r0-r12, sp, lr    |
| ARM64        | `DobbyRegisterContext`    | x0-x28, fp, lr, q0-q31* |
| x86          | `DobbyRegisterContext`    | eax, ebx, ecx, edx, ebp, esp, edi, esi |
| x86_64       | `DobbyRegisterContext`    | rax, rbx, rcx, rdx, rbp, rsp, rdi, rsi, r8-r15 |

*Note: For ARM64, access to q8-q31 registers requires enabling the full floating-point register pack option.

Sources: [include/dobby.h:18-107]()

## Usage Example

Here's a practical example of using DobbyInstrument to monitor function calls:

```cpp
// Define a callback handler
void common_handler(void *address, DobbyRegisterContext *ctx) {
  auto iter = func_map->find(address);
  if (iter != func_map->end()) {
    INFO_LOG("func %s:%p invoke", iter->second, iter->first);
  }
}

// Instrument a function
void *socket_func = DobbySymbolResolver(NULL, "socket");
if (socket_func) {
  DobbyInstrument(socket_func, common_handler);
}
```

This example monitors calls to the "socket" function and logs each invocation.

Sources: [examples/socket_example.cc:70-75](), [examples/socket_example.cc:108-111]()

## Limitations and Considerations

- Unlike DobbyHook, DobbyInstrument only supports a pre-handler callback and does not provide a mechanism for post-execution callbacks.
- The register context provided to the pre-handler is read-only and modifications will not affect the original function's execution.
- Using DobbyInstrument has less overhead than DobbyHook when you only need to monitor function calls without modifying behavior.
- For ARM64 architecture, accessing floating-point registers q8-q31 requires enabling the full floating-point register pack via CMake option (`FullFloatingPointRegisterPack`).

Sources: [CMakeLists.txt:23-24](), [CMakeLists.txt:47-50](), [include/dobby.h:125-126]()

## Integration with Other Dobby Components

DobbyInstrument works in conjunction with other Dobby components:

```mermaid
flowchart LR
    subgraph "Dobby Core API"
        DI["DobbyInstrument"]
        DH["DobbyHook"]
        DCP["DobbyCodePatch"]
    end
    
    subgraph "Routing System"
        IR["InstrumentRouting"]
        IHR["InlineHookRouting"]
    end
    
    subgraph "Memory Management"
        NMA["NearMemoryAllocator"]
        CP["CodePatch"]
    end
    
    subgraph "Trampoline System"
        CT["ClosureTrampoline"]
        NBT["NearBranchTrampoline"]
    end
    
    DI --> IR
    IR --> CT
    IR --> NMA
    IR --> CP
    
    DH --> IHR
    IHR --> CT
    IHR --> NMA
    IHR --> NBT
    IHR --> CP
```

Sources: [source/dobby.cpp:1-53](), [source/InterceptRouting/InstrumentRouting.h:1-76](), [source/InterceptRouting/InlineHookRouting.h:1-70]()

## Cross-Platform Support

DobbyInstrument is supported across all platforms and architectures that Dobby targets:

| Architecture | Platform |
|--------------|----------|
| ARM          | iOS, Android, Linux |
| ARM64        | iOS, macOS, Android, Linux |
| x86          | Windows, macOS, Linux |
| x86_64       | Windows, macOS, Linux |

Sources: [CMakeLists.txt:95-196]()

---

# Page: Symbol Resolution

# Symbol Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [builtin-plugin/SymbolResolver/CMakeLists.txt](builtin-plugin/SymbolResolver/CMakeLists.txt)
- [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc](builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc)
- [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc](builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc)
- [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver_priv.h](builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver_priv.h)
- [builtin-plugin/SymbolResolver/macho/macho_ctx.cc](builtin-plugin/SymbolResolver/macho/macho_ctx.cc)
- [builtin-plugin/SymbolResolver/macho/macho_ctx.h](builtin-plugin/SymbolResolver/macho/macho_ctx.h)
- [builtin-plugin/SymbolResolver/macho/shared-cache/dyld_cache_format.h](builtin-plugin/SymbolResolver/macho/shared-cache/dyld_cache_format.h)
- [tests/test_native.cpp](tests/test_native.cpp)

</details>



Symbol Resolution is a core subsystem within the Dobby framework that locates and resolves symbols (function addresses) across different executable formats. This system is essential for the hooking process as it allows Dobby to find target functions by name when direct addresses are not known.

## Purpose and Role

The Symbol Resolution system provides a unified API for resolving symbols across different executable formats and platforms. It's primarily used to:

1. Find the memory address of a function by its name
2. Support cross-platform symbol resolution (Mach-O, ELF, and PE formats)
3. Enable hooking of functions by name rather than hardcoded addresses

Sources: [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc:23-114](), [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:218-238]()

## Architecture Overview

The Symbol Resolution system uses a platform-dependent approach to locate symbols in memory, with specialized implementations for each supported executable format.

```mermaid
graph TD
    A["DobbySymbolResolver API"] --> B{"Platform Detection"}
    B -->|Darwin| C["Mach-O Resolver"]
    B -->|Linux/Android| D["ELF Resolver"]
    B -->|Windows| E["PE Resolver"]
    
    C --> F["Shared Cache\nResolution"]
    C --> G["Mach-O File\nResolution"]
    
    D --> H["dlsym()\nResolution"]
    D --> I["ELF Internal\nResolution"]
    
    F --> J["Symbol Table\nIteration"]
    G --> J
    H --> J
    I --> J
    E --> J
    
    J --> K["Return Symbol\nAddress"]
```

Diagram: Symbol Resolution System Architecture

Sources: [builtin-plugin/SymbolResolver/CMakeLists.txt:11-46](), [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc:23-114](), [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:218-238]()

## Public API

The Symbol Resolution system exposes a single function that serves as the entry point for all symbol resolution requests:

```
void *DobbySymbolResolver(const char *image_name, const char *symbol_name_pattern);
```

Parameters:
- `image_name`: The name of the library/module to search in (can be NULL to search all)
- `symbol_name_pattern`: The name of the symbol to find

Return value:
- The memory address of the resolved symbol, or NULL if not found

Example usage:
```c
void *dlopen_addr = DobbySymbolResolver("dyld", "_dlopen");
if (dlopen_addr) {
    DobbyHook(dlopen_addr, my_dlopen_replacement, &original_dlopen);
}
```

Sources: [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc:23-114](), [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:218-238](), [tests/test_native.cpp:39-48]()

## Platform-Specific Implementations

### Mach-O Symbol Resolution (Darwin)

The Mach-O symbol resolver is used on macOS and iOS platforms. It handles the unique aspects of Mach-O binaries, including shared cache optimization.

```mermaid
flowchart TD
    A["DobbySymbolResolver\n(image_name, symbol_name)"] --> B{"Process Modules"}
    B --> C{"Image Filter"}
    C -->|"Match"| D{"Check Shared Cache"}
    C -->|"No Match"| B
    
    D -->|"In Shared Cache"| E["shared_cache_get_symbol_table"]
    D -->|"Not in Shared Cache"| F["macho_ctx.symbol_resolve"]
    
    E --> G["macho_iterate_symbol_table"]
    F --> H{"Symbol Found?"}
    G --> H
    
    H -->|"Yes"| I["Return Address + Slide"]
    H -->|"No"| J{"More Modules?"}
    
    J -->|"Yes"| B
    J -->|"No"| K["Special Handling for dyld"]
    
    K --> L["Return Result/NULL"]
```

Diagram: Mach-O Symbol Resolution Process

Key components:
- **ProcessRuntime::getModuleMap()**: Gets list of loaded modules
- **shared_cache_ctx**: Handles optimization for libraries in the shared cache
- **macho_ctx**: Contains methods for symbol resolution within a Mach-O binary
- **Special dyld handling**: Specific code path for resolving symbols in the dyld library

Sources: [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc:23-114](), [builtin-plugin/SymbolResolver/macho/macho_ctx.cc:178-201](), [builtin-plugin/SymbolResolver/macho/macho_ctx.cc:384-419]()

### ELF Symbol Resolution (Linux/Android)

The ELF symbol resolver works on Linux and Android platforms, handling the ELF binary format.

```mermaid
flowchart TD
    A["DobbySymbolResolver\n(image_name, symbol_name)"] --> B["dlsym(RTLD_DEFAULT, symbol)"]
    
    B --> C{"Symbol Found?"}
    C -->|"Yes"| D["Return Symbol Address"]
    C -->|"No"| E["resolve_elf_internal_symbol"]
    
    E --> F{"Image Name\nProvided?"}
    F -->|"Yes"| G["Get Specific Module"]
    F -->|"No"| H["Iterate All Modules"]
    
    G --> I["Map Module File"]
    H --> I
    
    I --> J["elf_ctx_init"]
    J --> K["elf_ctx_iterate_symbol_table"]
    
    K --> L{"Symbol Found?"}
    L -->|"Yes"| M["Calculate Runtime Address"]
    L -->|"No"| N{"More Modules?"}
    
    M --> O["Return Symbol Address"]
    N -->|"Yes"| H
    N -->|"No"| P["Return NULL"]
```

Diagram: ELF Symbol Resolution Process

Key components:
- **dlsym()**: First attempt using standard dynamic linker functions
- **resolve_elf_internal_symbol()**: Internal fallback for symbols not exposed via dlsym
- **elf_ctx_t**: Structure for handling ELF format details
- **elf_ctx_iterate_symbol_table()**: Method for iterating through symbol tables

Sources: [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:218-238](), [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:167-213](), [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:138-147]()

## Symbol Resolution Process in Detail

### Mach-O Symbol Resolution

The Mach-O symbol resolution process supports multiple resolution methods:

1. **Symbol Table Resolution**:
   - Searches in the symbol table (`nlist_t`) of the binary
   - Handles both direct symbol names and names with leading underscores

2. **Exported Symbol Resolution**:
   - Uses the export trie to find exported symbols
   - Handles different types of exports (regular, thread-local, absolute)

```
Symbol Table Resolution Approach:
1. Get symtab and strtab from the Mach-O header
2. Iterate through symbol table entries
3. Match symbol names (with and without leading underscore)
4. Apply slide adjustments for runtime address calculation
```

```
Exported Symbol Resolution Approach:
1. Find export trie information in the Mach-O header
2. Walk the trie structure to locate the symbol
3. Process export flags to determine the actual address
4. Apply adjustments based on symbol type
```

Sources: [builtin-plugin/SymbolResolver/macho/macho_ctx.cc:178-201](), [builtin-plugin/SymbolResolver/macho/macho_ctx.cc:334-383](), [builtin-plugin/SymbolResolver/macho/macho_ctx.cc:384-419]()

### Shared Cache Optimization

On iOS and macOS, many system libraries are stored in a shared cache for optimization. The symbol resolver has special handling for this case:

1. Initialize shared cache context once
2. Check if a module is contained in the shared cache
3. Get the symbol table specific to that module within the shared cache
4. Apply runtime slide adjustment to the resulting address

This optimization significantly improves the speed of symbol resolution for system libraries.

Sources: [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc:51-73]()

### ELF Symbol Resolution Details

ELF symbol resolution follows a tiered approach:

1. Try standard `dlsym()` first for speed and compatibility
2. If that fails, fall back to internal ELF parsing:
   - Map the library file from disk
   - Parse ELF headers and sections
   - Locate symbol and string tables
   - Iterate through symbols to find a match
   - Calculate runtime address based on module load address

The internal resolution is particularly useful for symbols that aren't exported via the standard dynamic linking mechanism.

Sources: [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:167-213](), [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:138-147]()

## Data Structures

### Mach-O Context

The `macho_ctx_t` struct is central to Mach-O symbol resolution, containing all the necessary information about a Mach-O binary:

| Field | Purpose |
|-------|---------|
| `header` | Pointer to the Mach-O header |
| `slide` | ASLR slide value for runtime address calculation |
| `linkedit_base` | Base address of the LINKEDIT segment |
| `symtab` | Pointer to the symbol table |
| `strtab` | Pointer to the string table |
| `segments[]` | Array of segment commands |

Sources: [builtin-plugin/SymbolResolver/macho/macho_ctx.h:31-87]()

### ELF Context

The `elf_ctx_t` struct handles ELF format parsing:

| Field | Purpose |
|-------|---------|
| `header` | Pointer to the ELF header |
| `load_bias` | Load bias for address calculation |
| `sym_sh_` | Pointer to the symbol section header |
| `dynsym_sh_` | Pointer to the dynamic symbol section header |
| `symtab_` | Pointer to the symbol table |
| `strtab_` | Pointer to the string table |

Sources: [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:18-43]()

## Integration with Dobby Framework

The Symbol Resolution system integrates with the rest of the Dobby framework primarily through the hooking API. Functions like `DobbyHook` can accept either direct function addresses or can use `DobbySymbolResolver` to find addresses by name.

This allows for more flexible and maintainable code, as users can hook functions by name without needing to know their exact addresses, which can change between different versions of libraries or operating systems.

```
Typical Usage Flow:
1. Resolve symbol address using DobbySymbolResolver
2. Use the address with DobbyHook or DobbyInstrument
3. Hook or instrument the target function
```

Example from test code:
```c
auto sym_addr = DobbySymbolResolver("dyld", "_dlopen");
LOG("dlopen: %p", sym_addr);
install_hook_dlopen(sym_addr);
```

Sources: [tests/test_native.cpp:39-48]()

## Performance Considerations

The Symbol Resolution system is optimized for performance in several ways:

1. **Platform-specific optimizations**:
   - Darwin: Shared cache optimization for system libraries
   - Linux: Using `dlsym()` first before falling back to more expensive methods

2. **Caching mechanisms**:
   - The shared cache context is initialized only once

3. **Early termination**:
   - Returns as soon as a symbol is found rather than checking all possible locations

These optimizations are important because symbol resolution is often a performance-critical operation, especially when hooking multiple functions at startup.

Sources: [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc:51-73](), [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:218-238]()

---

# Page: Mach-O Symbol Resolution

# Mach-O Symbol Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [builtin-plugin/SymbolResolver/CMakeLists.txt](builtin-plugin/SymbolResolver/CMakeLists.txt)
- [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc](builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc)
- [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc](builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc)
- [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver_priv.h](builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver_priv.h)
- [builtin-plugin/SymbolResolver/macho/macho_ctx.cc](builtin-plugin/SymbolResolver/macho/macho_ctx.cc)
- [builtin-plugin/SymbolResolver/macho/macho_ctx.h](builtin-plugin/SymbolResolver/macho/macho_ctx.h)
- [builtin-plugin/SymbolResolver/macho/shared-cache/dyld_cache_format.h](builtin-plugin/SymbolResolver/macho/shared-cache/dyld_cache_format.h)
- [tests/test_native.cpp](tests/test_native.cpp)

</details>



## Purpose and Scope

This document details the Mach-O symbol resolution system in Dobby, focusing on how the framework locates function symbols within macOS and iOS Mach-O binaries. Symbol resolution is a critical component that enables Dobby to hook functions by their symbolic names rather than raw memory addresses. For information about symbol resolution for other executable formats, see [ELF Symbol Resolution](#4.2).

## Overview

The Mach-O symbol resolution system is responsible for locating the memory address of a function or variable given its symbolic name and optionally the library (image) name it belongs to. This system handles the complexities of Mach-O binary format, including symbol tables, export tries, and Apple's shared cache mechanism.

```mermaid
graph TD
    A["DobbySymbolResolver()"] --> B["Process Module Enumeration"]
    B --> C{"Image Name Filter"}
    C -->|"Match"| D["Symbol Resolution"]
    C -->|"No Match"| B
    
    D --> E{"Is in Shared Cache?"}
    E -->|"Yes"| F["Shared Cache Resolution"]
    E -->|"No"| G["Standard Mach-O Resolution"]
    
    F --> H["shared_cache_get_symbol_table()"]
    H --> I["macho_iterate_symbol_table()"]
    
    G --> J["macho_ctx_t::symbol_resolve()"]
    J --> K["Symbol Table Resolution"]
    J --> L["Export Trie Resolution"]
    
    K --> M{"Symbol Found?"}
    L --> M
    M -->|"Yes"| N["Return Address"]
    M -->|"No"| O["Try Next Module or Return NULL"]
```

Sources: [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc:23-114](), [builtin-plugin/SymbolResolver/macho/macho_ctx.cc:385-419]()

## Architecture

### Component Structure

The Mach-O symbol resolution system consists of several key components that work together:

```mermaid
classDiagram
    class DobbySymbolResolver {
        +resolve(image_name, symbol_name): address
    }
    
    class ProcessRuntime {
        +getModuleMap(): modules
    }
    
    class macho_ctx_t {
        +header: mach_header_t*
        +slide: uintptr_t
        +symtab: nlist_t*
        +strtab: char*
        +symbol_resolve(symbol_name): address
        +iterate_symbol_table(symbol_name): address
        +iterate_exported_symbol(symbol_name): address
    }
    
    class shared_cache_ctx_t {
        +mmap_shared_cache: bool
        +runtime_slide: uintptr_t
        +shared_cache_load_symbols(): void
        +shared_cache_get_symbol_table(): void
        +shared_cache_is_contain(): bool
    }
    
    DobbySymbolResolver --> ProcessRuntime: uses
    DobbySymbolResolver --> macho_ctx_t: uses
    DobbySymbolResolver --> shared_cache_ctx_t: uses for iOS/macOS
```

Sources: [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc:23-114](), [builtin-plugin/SymbolResolver/macho/macho_ctx.h:31-87]()

## Core Components

### 1. DobbySymbolResolver

The `DobbySymbolResolver` function is the main entry point for symbol resolution across all platforms. For Mach-O binaries, it:

1. Retrieves the list of loaded modules using `ProcessRuntime::getModuleMap()`
2. Filters modules based on the provided image name
3. Attempts to resolve the symbol using shared cache or direct Mach-O resolution methods
4. Handles special cases like `dyld` resolution

```
PUBLIC void *DobbySymbolResolver(const char *image_name, const char *symbol_name_pattern)
```

Sources: [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc:23-114]()

### 2. macho_ctx_t

The `macho_ctx_t` class encapsulates the Mach-O header and provides methods to access and interpret its contents for symbol resolution:

| Method | Purpose |
|--------|---------|
| `symbol_resolve()` | Main method that tries all symbol resolution strategies |
| `iterate_symbol_table()` | Searches the symbol table (LC_SYMTAB) |
| `iterate_exported_symbol()` | Searches the export trie (LC_DYLD_INFO or LC_DYLD_EXPORTS_TRIE) |
| `sect()` | Locates a specific section within a segment |

Sources: [builtin-plugin/SymbolResolver/macho/macho_ctx.h:31-87](), [builtin-plugin/SymbolResolver/macho/macho_ctx.cc:41-419]()

### 3. shared_cache_ctx_t

On iOS and newer versions of macOS, many system libraries are stored in a shared cache to improve performance. The `shared_cache_ctx_t` handles symbols within this cache:

```mermaid
flowchart TD
    A["shared_cache_ctx_t"] -->|"Initialize"| B["shared_cache_ctx_init()"]
    B --> C["shared_cache_load_symbols()"]
    
    D["DobbySymbolResolver()"] -->|"Check if in cache"| E["shared_cache_is_contain()"]
    E -->|"Yes"| F["shared_cache_get_symbol_table()"]
    F --> G["macho_iterate_symbol_table()"]
    G -->|"Apply slide"| H["Return resolved address"]
```

Sources: [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc:51-73]()

## Symbol Resolution Strategies

### 1. Symbol Table Resolution

The symbol table resolution scans through the symbol table (`LC_SYMTAB` command) looking for a matching symbol:

```
uintptr_t macho_ctx_t::iterate_symbol_table(const char *symbol_name_pattern) {
    // For each symbol in the symbol table:
    //   - Check if it has a value
    //   - Check if name matches symbol_name_pattern
    //   - Also check without leading underscore (C name mangling)
    // Return the symbol value if found, or 0
}
```

Sources: [builtin-plugin/SymbolResolver/macho/macho_ctx.cc:178-201]()

### 2. Export Trie Resolution

The newer Mach-O format uses a trie data structure for exported symbols. This offers faster lookups than linear scanning:

```
uintptr_t macho_ctx_t::iterate_exported_symbol(const char *symbol_name, uint64_t *out_flags) {
    // Find export trie in LINKEDIT segment 
    // Walk the trie to find the symbol
    // Handle special cases (reexports, etc.)
    // Return the symbol address if found, or 0
}
```

The trie walking algorithm is implemented in `tail_walk()` function which efficiently traverses the export trie.

Sources: [builtin-plugin/SymbolResolver/macho/macho_ctx.cc:251-373]()

## Mach-O Binary Structure

To understand how symbol resolution works, it's important to understand the relevant Mach-O structures:

```mermaid
graph TD
    A["mach_header_t"] --> B["Load Commands"]
    B --> C["LC_SEGMENT_64"]
    B --> D["LC_SYMTAB"]
    B --> E["LC_DYSYMTAB"]
    B --> F["LC_DYLD_INFO or LC_DYLD_EXPORTS_TRIE"]
    
    C --> G["__TEXT segment"]
    C --> H["__DATA segment"]
    C --> I["__LINKEDIT segment"]
    
    D --> J["Symbol Table"]
    E --> K["Dynamic Symbol Table"]
    F --> L["Export Trie"]
    
    I --> J
    I --> K
    I --> L
```

Mach-O binary formats organize symbols in different ways:

1. **Symbol Table (LC_SYMTAB)**: Contains all symbols including debug symbols
2. **Dynamic Symbol Table (LC_DYSYMTAB)**: Contains symbols needed for dynamic linking
3. **Export Trie (LC_DYLD_INFO/LC_DYLD_EXPORTS_TRIE)**: Optimized structure for exported symbols

Sources: [builtin-plugin/SymbolResolver/macho/macho_ctx.cc:41-148]()

## Shared Cache System

The iOS/macOS Shared Cache is an optimization where system libraries are combined into a single cache file to improve load times and memory usage:

```mermaid
graph TD
    A["iOS/macOS Process"] --> B["dyld"]
    B --> C{"Library in Shared Cache?"}
    C -->|"Yes"| D["Load from Shared Cache"]
    C -->|"No"| E["Load from Filesystem"]
    
    F["DobbySymbolResolver()"] --> G{"Module in Shared Cache?"}
    G -->|"Yes"| H["shared_cache_get_symbol_table()"]
    G -->|"No"| I["Regular Mach-O Resolution"]
```

Dobby's shared cache handling:

1. Initializes the shared cache context once (`shared_cache_ctx_init`)
2. Loads symbols from the shared cache (`shared_cache_load_symbols`)
3. When resolving a symbol, checks if the module is in the shared cache
4. If it is, uses the shared cache's symbol table
5. Applies the runtime slide to the resolved address

Sources: [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc:51-73]()

## Special Case: dyld Resolution

The dynamic linker (`dyld`) requires special handling in some cases:

1. It's not iterated through the normal module list
2. The code retrieves dyld's load address from task information
3. It then resolves symbols within dyld
4. For older versions where dyld isn't in the shared cache, it falls back to file-based resolution

Sources: [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc:83-106]()

## Using the Mach-O Symbol Resolver

The following example demonstrates how to use `DobbySymbolResolver` to find a function in a specific library:

```c
// Find dlopen in dyld
void *dlopen_addr = DobbySymbolResolver("dyld", "_dlopen");

// Find a system function (searches all modules)
void *execve_addr = DobbySymbolResolver(NULL, "_execve");

// Use the resolved address with Dobby hooking functions
if (dlopen_addr) {
    DobbyHook(dlopen_addr, my_dlopen_replacement, &orig_dlopen);
}
```

For real-world usage examples, see the test code that demonstrates resolving and hooking `dlopen` and `execve`.

Sources: [tests/test_native.cpp:39-71]()

## Resolution Algorithm Flow

The complete symbol resolution process follows this algorithm:

1. Iterate through all loaded modules (or just one if image_name is specified)
2. For each matching module:
   - Check if it's in the shared cache
   - If yes, try to resolve from the shared cache symbol table
   - If no or if not found, try to resolve using the module's symbol table and export trie
3. If the symbol is found, return its address
4. If not found in any module, handle special cases like dyld
5. If still not found, return NULL

This ensures that Dobby can find symbols efficiently in all parts of macOS/iOS applications, whether they're in the shared cache, dynamically loaded libraries, or the main executable.

Sources: [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc:23-114]()

---

# Page: ELF Symbol Resolution

# ELF Symbol Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [builtin-plugin/SymbolResolver/CMakeLists.txt](builtin-plugin/SymbolResolver/CMakeLists.txt)
- [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc](builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc)
- [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc](builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc)
- [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver_priv.h](builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver_priv.h)
- [builtin-plugin/SymbolResolver/macho/macho_ctx.cc](builtin-plugin/SymbolResolver/macho/macho_ctx.cc)
- [builtin-plugin/SymbolResolver/macho/macho_ctx.h](builtin-plugin/SymbolResolver/macho/macho_ctx.h)
- [builtin-plugin/SymbolResolver/macho/shared-cache/dyld_cache_format.h](builtin-plugin/SymbolResolver/macho/shared-cache/dyld_cache_format.h)
- [tests/test_native.cpp](tests/test_native.cpp)

</details>



This document details the Executable and Linkable Format (ELF) symbol resolution system used by Dobby on Linux and Android platforms. It explains how Dobby locates and resolves function symbols in ELF binaries, which is essential for hooking functions across the system. For Mach-O symbol resolution on Darwin platforms, see [Mach-O Symbol Resolution](#4.1).

## Overview

The ELF symbol resolution system provides a way to find the memory address of a function or variable given its name and optionally the library it belongs to. This functionality is crucial for Dobby's hooking mechanism, as it needs to locate the original function before it can be hooked.

The implementation resolves symbols through both standard dynamic linker facilities (`dlsym`) and direct ELF parsing for cases where the dynamic linker cannot resolve the symbol.

Sources: [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:218-238]()

## Architecture

### ELF Symbol Resolution Process

```mermaid
flowchart TD
    A["DobbySymbolResolver(image_name, symbol_name)"] --> B{"Try dlsym(RTLD_DEFAULT, symbol_name)"}
    B -->|Success| C["Return resolved address"]
    B -->|Failure| D["resolve_elf_internal_symbol(image_name, symbol_name)"]
    
    D --> E{"Library specified?"}
    E -->|Yes| F["Load specified library ELF file"]
    E -->|No| G["Iterate through all loaded modules"]
    
    F --> H["Parse ELF file structure"]
    G --> H
    
    H --> I["Extract symbol tables (.symtab and .dynsym)"]
    I --> J["Search symbol in tables"]
    J --> K{"Symbol found?"}
    K -->|Yes| L["Calculate runtime address"]
    K -->|No| M["Move to next module (if iterating)"]
    
    L --> C
    M -->|More modules| G
    M -->|No more modules| N["Return NULL"]
```

Sources: [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:218-238](), [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:167-213]()

### ELF Context Structure

The `elf_ctx_t` structure is the central data structure that holds all information parsed from an ELF file:

```mermaid
classDiagram
    class elf_ctx_t {
        void* header
        uintptr_t load_bias
        ElfW(Shdr)* sym_sh_
        ElfW(Shdr)* dynsym_sh_
        const char* strtab_
        ElfW(Sym)* symtab_
        const char* dynstrtab_
        ElfW(Sym)* dynsymtab_
        size_t nbucket_
        size_t nchain_
        uint32_t* bucket_
        uint32_t* chain_
        size_t gnu_nbucket_
        uint32_t* gnu_bucket_
        uint32_t* gnu_chain_
        uint32_t gnu_maskwords_
        uint32_t gnu_shift2_
        ElfW(Addr)* gnu_bloom_filter_
    }
```

Sources: [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:18-43]()

## Core Components

### ELF Context Initialization

The `elf_ctx_init` function initializes an ELF context by parsing the ELF header and extracting key information:

1. Locates and processes the program headers to determine load bias
2. Processes section headers to locate symbol tables and string tables
3. Sets up references to both the regular symbol table (.symtab) and the dynamic symbol table (.dynsym)

Sources: [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:68-136]()

### Symbol Table Iteration

Dobby provides two functions for iterating through symbol tables:

1. `iterate_symbol_table_impl`: A helper function that loops through a symbol table to find a matching symbol name
2. `elf_ctx_iterate_symbol_table`: The main iteration function that first checks the regular symbol table (.symtab) and then falls back to the dynamic symbol table (.dynsym)

This two-tier approach ensures maximum symbol coverage - the regular symbol table typically contains more symbols but may not be available in stripped binaries.

Sources: [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:138-165]()

## Symbol Resolution Process

### DobbySymbolResolver

The main entry point for symbol resolution is the `DobbySymbolResolver` function:

```mermaid
sequenceDiagram
    participant Caller
    participant DobbySymbolResolver
    participant dlsym
    participant resolve_elf_internal_symbol
    participant elf_ctx_init
    participant elf_ctx_iterate_symbol_table
    
    Caller->>DobbySymbolResolver: DobbySymbolResolver(image_name, symbol_name)
    DobbySymbolResolver->>dlsym: dlsym(RTLD_DEFAULT, symbol_name)
    
    alt Symbol found via dlsym
        dlsym-->>DobbySymbolResolver: Return address
        DobbySymbolResolver-->>Caller: Return address
    else Symbol not found via dlsym
        DobbySymbolResolver->>resolve_elf_internal_symbol: resolve_elf_internal_symbol(image_name, symbol_name)
        
        alt Image name specified
            resolve_elf_internal_symbol->>ProcessRuntime: getModule(library_name)
            ProcessRuntime-->>resolve_elf_internal_symbol: Module info
        else No image name specified
            resolve_elf_internal_symbol->>ProcessRuntime: getModuleMap()
            ProcessRuntime-->>resolve_elf_internal_symbol: All modules
        end
        
        resolve_elf_internal_symbol->>MmapFileManager: Map ELF file
        MmapFileManager-->>resolve_elf_internal_symbol: File memory
        
        resolve_elf_internal_symbol->>elf_ctx_init: elf_ctx_init(&ctx, file_mem)
        elf_ctx_init-->>resolve_elf_internal_symbol: Initialized context
        
        resolve_elf_internal_symbol->>elf_ctx_iterate_symbol_table: elf_ctx_iterate_symbol_table(&ctx, symbol_name)
        elf_ctx_iterate_symbol_table-->>resolve_elf_internal_symbol: Symbol offset or NULL
        
        alt Symbol found
            resolve_elf_internal_symbol->>resolve_elf_internal_symbol: Calculate runtime address
            resolve_elf_internal_symbol-->>DobbySymbolResolver: Return address
            DobbySymbolResolver-->>Caller: Return address
        else Symbol not found
            resolve_elf_internal_symbol-->>DobbySymbolResolver: Return NULL
            DobbySymbolResolver-->>Caller: Return NULL
        end
    end
```

Sources: [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:218-238]()

### Internal Symbol Resolution

The `resolve_elf_internal_symbol` function handles cases where `dlsym` fails to resolve a symbol:

1. If a library name is provided, it attempts to find the symbol in just that library
2. If no library is specified, it iterates through all loaded modules in the process
3. For each module/library, it memory maps the ELF file and parses its symbol tables
4. When a symbol is found, it calculates the runtime address by applying the load bias

Sources: [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:167-213]()

## Address Calculation

An important aspect of ELF symbol resolution is calculating the correct runtime address of a symbol. The calculation takes into account:

1. **Symbol offset**: The offset of the symbol within the ELF file
2. **Module load address**: The base address where the module is loaded in memory
3. **Load bias**: The difference between the file's virtual addresses and actual runtime addresses

The final formula is:
```
runtime_address = symbol_offset + module_load_address - (file_address - load_bias)
```

This accounts for ASLR (Address Space Layout Randomization) and ensures the symbol points to the correct memory location at runtime.

Sources: [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:184-186](), [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:204-206]()

## Integration with Dobby Framework

The ELF symbol resolver is a key component of Dobby's cross-platform symbol resolution system:

```mermaid
flowchart TB
    A["DobbyHook/DobbyInstrument"] --> B["DobbySymbolResolver"]
    
    B --> C{"Platform Check"}
    C -->|"Linux/Android"| D["ELF Symbol Resolver"]
    C -->|"Darwin"| E["Mach-O Symbol Resolver"]
    C -->|"Windows"| F["PE Symbol Resolver"]
    
    D --> G["resolve_elf_internal_symbol"]
    G --> H["elf_ctx_init"]
    G --> I["elf_ctx_iterate_symbol_table"]
    
    I --> J["Check .symtab"]
    I --> K["Check .dynsym"]
    
    J --> L["Return address if found"]
    K --> L
```

Sources: [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:218-238](), [builtin-plugin/SymbolResolver/CMakeLists.txt:34-41]()

## Usage Example

The following example demonstrates how to use `DobbySymbolResolver` to find a function and then hook it:

```cpp
// Find the address of the execve function
void *execve_addr = DobbySymbolResolver(NULL, "_execve");

// Check if we found the symbol
if (execve_addr) {
    // Instrument the function to log calls
    DobbyInstrument(execve_addr, [](void *, DobbyRegisterContext *ctx) {
        auto path = (char *)get_arg(ctx, 0);
        printf("execve called with path: %s\n", path);
    });
}
```

This example would log the path argument whenever `execve` is called in the process.

Sources: [tests/test_native.cpp:60-66]()

## Platform Compatibility

The ELF symbol resolver is specifically designed for Linux and Android platforms. The CMake configuration ensures that this resolver is only built and used on these platforms:

| Platform | Symbol Resolver |
|----------|----------------|
| Darwin (macOS/iOS) | Mach-O Symbol Resolver |
| Linux/Android | ELF Symbol Resolver |
| Windows | PE Symbol Resolver |

Sources: [builtin-plugin/SymbolResolver/CMakeLists.txt:11-45]()

---

# Page: Instruction Relocation

# Instruction Relocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc](source/InstructionRelocation/arm64/InstructionRelocationARM64.cc)
- [source/InstructionRelocation/x86/InstructionRelocationX86.cc](source/InstructionRelocation/x86/InstructionRelocationX86.cc)
- [source/InterceptRouting/InterceptRouting.h](source/InterceptRouting/InterceptRouting.h)
- [tests/test_insn_relo_arm64.cpp](tests/test_insn_relo_arm64.cpp)

</details>



## Purpose and Scope

The Instruction Relocation system in Dobby is responsible for analyzing and modifying instructions when they are moved from one memory location to another while preserving their original behavior. This is a critical component of the function hooking process, as it ensures that instructions from the original function can be executed correctly after being copied to a different location.

This system specifically handles position-dependent instructions (such as branches and PC-relative addressing) that would break if simply copied verbatim. For related components, see [InterceptRouting System](#2.1) which uses the instruction relocation mechanism during hook setup.

Sources: [source/InterceptRouting/InterceptRouting.h:86-109](), [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:336-344]()

## Position in Dobby Architecture

```mermaid
graph TD
    A["InterceptRouting"] -->|"uses"| B["Instruction Relocation"]
    C["DobbyHook API"] -->|"calls"| A
    
    subgraph "Instruction Relocation"
        B -->|"architecture-specific"| D["ARM/ARM64 Relocation"]
        B -->|"architecture-specific"| E["x86/x64 Relocation"]
        
        D -->|"handles"| F["Branch Instructions"]
        D -->|"handles"| G["PC-relative Loads"]
        D -->|"handles"| H["Address Generation"]
        
        E -->|"handles"| I["IP-relative References"]
    end
    
    B -->|"produces"| J["Relocated Code Block"]
    A -->|"uses"| J
```

Sources: [source/InterceptRouting/InterceptRouting.h:4-6](), [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:336-344]()

## Relocation Process

```mermaid
sequenceDiagram
    participant IR as "InterceptRouting"
    participant Relo as "InstructionRelocation"
    participant Arch as "Architecture-specific Handler"
    
    IR->>Relo: GenRelocateCodeAndBranch(buffer, origin, relocated)
    Relo->>Arch: Create relocation context
    
    loop For each instruction
        Arch->>Arch: Analyze instruction type
        
        alt Position-independent instruction
            Arch->>Arch: Copy instruction
        else Branch instruction
            Arch->>Arch: Replace with absolute jump
        else PC-relative load
            Arch->>Arch: Replace with absolute address load
        else PC-relative address
            Arch->>Arch: Replace with absolute address
        end
    end
    
    alt Branch parameter true
        Arch->>Arch: Add branch to original code
    end
    
    Arch->>Relo: Return relocated code block
    Relo->>IR: Return relocated code block
```

Sources: [source/InterceptRouting/InterceptRouting.h:84-109](), [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:164-334]()

## Core Components

The Instruction Relocation system consists of several key components:

1. **Relocation Context (`relo_ctx_t`)**: Maintains state during the relocation process, tracking:
   - Original code block address and size
   - Relocated code buffer
   - Current instruction positions
   
2. **Relocation Functions**:
   - `GenRelocateCode`: Relocates code without adding a final branch
   - `GenRelocateCodeAndBranch`: Relocates code and adds a branch back to the original code

3. **Architecture-specific Analyzers**: Identify position-dependent instructions and determine how to handle them

Sources: [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:110-162](), [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:336-344]()

## Architecture-Specific Implementation

Dobby's Instruction Relocation system has specialized implementations for different CPU architectures, with the most complex being ARM64 due to its extensive use of PC-relative addressing.

### ARM64 Implementation

The ARM64 implementation must handle several types of position-dependent instructions:

| Instruction Type | Description | Handling Method |
|------------------|-------------|----------------|
| B/BL | Branch/Branch with Link | Replace with load of absolute address + indirect branch |
| LDR literal | Load from literal pool | Replace with load of absolute address + memory load |
| ADR/ADRP | Address generation | Replace with move of absolute address |
| B.cond | Conditional branch | Invert condition, branch around absolute jump code |
| CBZ/CBNZ | Compare and branch | Invert condition, branch around absolute jump code |
| TBZ/TBNZ | Test bit and branch | Invert condition, branch around absolute jump code |

For example, a branch instruction like:
```
B label  ; branch to PC + offset
```

Is replaced with something like:
```
LDR x16, =absolute_address  ; Load absolute address
BR x16                      ; Branch to absolute address
```

Sources: [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:167-334](), [tests/test_insn_relo_arm64.cpp:43-97]()

### x86 Implementation

The x86 implementation handles a different set of position-dependent instructions:

- Near jumps and calls (relative to instruction pointer)
- RIP-relative addressing (x86-64 only)

The implementation uses a decoder to identify these instructions and replace them with absolute versions when needed.

Sources: [source/InstructionRelocation/x86/InstructionRelocationX86.cc:16-80]()

## Relocation Workflow Example

```mermaid
graph TD
    subgraph "Original Code"
        A["B label"] -->|"PC+offset"| B["label:"]
    end
    
    subgraph "Relocation Process"
        C["Analyze 'B label'"] -->|"identify as branch"| D["Replace with absolute jump"]
    end
    
    subgraph "Relocated Code"
        E["LDR x16, =absolute_addr"] --> F["BR x16"]
    end
    
    A -->|"relocated"| C
    D -->|"produces"| E
    B -->|"address captured"| D
```

Sources: [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:178-191]()

## Integration with Function Hooking

When Dobby hooks a function, the following sequence occurs involving Instruction Relocation:

1. A fixed number of bytes are taken from the target function's prologue
2. These bytes are analyzed and relocated to a trampoline area
3. The original bytes are replaced with a jump to the hook function
4. The hook function can call the original function by jumping to the relocated code

This is achieved by the `InterceptRouting::GenerateRelocatedCode` method, which:

1. Calls `GenRelocateCodeAndBranch` to relocate the code
2. Stores the relocated code block for later use
3. Sets up the execution flow between the hook, original, and relocated code

Sources: [source/InterceptRouting/InterceptRouting.h:84-109]()

## Instruction Detection Utilities

ARM64 instruction analysis relies on several helper functions to identify instruction types:

```
inst_is_b_bl          - Identifies branch instructions
inst_is_ldr_literal   - Identifies literal loads
inst_is_adr          - Identifies address generation instructions
inst_is_adrp         - Identifies page address generation instructions
inst_is_b_cond       - Identifies conditional branches
inst_is_compare_b    - Identifies compare and branch instructions
inst_is_test_b       - Identifies test and branch instructions
```

These functions examine the instruction's bit patterns to determine its type and thus how it should be handled during relocation.

Sources: [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:82-108]()

## Challenges and Considerations

1. **Architecture-specific intricacies**: Each architecture has unique instruction formats and addressing modes that require specialized handling.

2. **Code size expansion**: Relocated code is often larger than the original, as position-dependent instructions may need to be replaced with multiple instructions.

3. **Register usage**: The relocation process needs temporary registers to perform operations, which must be chosen carefully to avoid conflicts.

4. **Memory management**: Relocated code blocks need to be allocated in executable memory regions, which has security implications.

Sources: [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:164-334](), [source/InstructionRelocation/x86/InstructionRelocationX86.cc:16-70]()

## Conclusion

The Instruction Relocation system is a critical foundation for Dobby's function hooking capabilities. By correctly handling position-dependent instructions, it ensures that original code can be safely moved and executed from different memory locations, which is essential for non-intrusive hooking and instrumentation.

---

# Page: ARM/ARM64 Instruction Relocation

# ARM/ARM64 Instruction Relocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc](source/InstructionRelocation/arm64/InstructionRelocationARM64.cc)
- [source/InstructionRelocation/x86/InstructionRelocationX86.cc](source/InstructionRelocation/x86/InstructionRelocationX86.cc)
- [source/InterceptRouting/InterceptRouting.h](source/InterceptRouting/InterceptRouting.h)
- [tests/test_insn_relo_arm64.cpp](tests/test_insn_relo_arm64.cpp)

</details>



## Purpose and Scope

This document details how Dobby handles instruction relocation for ARM and ARM64 architectures. Instruction relocation is a crucial component of function hooking, enabling instructions to be moved from their original location to a new memory area while preserving their functionality. This is particularly challenging on ARM/ARM64 due to the prevalence of position-dependent instructions.

For information about instruction relocation for x86/x64 architectures, see [x86/x64 Instruction Relocation](#5.2).

## Overview

Instruction relocation in ARM/ARM64 is necessary because many instructions use PC-relative addressing, meaning they encode offsets relative to the program counter. When copying these instructions to a different memory location, these offsets must be adjusted or the instructions must be replaced with equivalent sequences that work in the new location.

```mermaid
flowchart TD
    A["InterceptRouting"] --> B["InstructionRelocation"]
    B --> C["ARM/ARM64 Relocation"]
    B --> D["x86/x64 Relocation"]
    C --> E["Relocate Instructions"]
    E --> F["Analyze Instruction Type"]
    F --> G["Modify or Replace Instruction"]
    G --> H["Generate Trampoline Code"]
    C --> I["Handle Position-Dependent Instructions"]
    I --> J["Branch (B/BL)"]
    I --> K["Load Literal (LDR)"]
    I --> L["Address Calculation (ADR/ADRP)"]
    I --> M["Conditional Branches (B.cond)"]
    I --> N["Compare & Branch (CBZ/CBNZ)"]
    I --> O["Test & Branch (TBZ/TBNZ)"]
```

Sources: [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:1-169]()

## Relocation Context

The relocation process is managed through a context structure called `relo_ctx_t`, which maintains:

- Original code block information
- Relocated code buffer
- Current cursor positions in both original and relocated code
- Statistics about relocated instructions

```mermaid
classDiagram
    class relo_ctx_t {
        +addr_t cursor
        +uint32_t relocated_insn_count
        +CodeMemBlock* origin
        +CodeMemBlock relocated
        +CodeMemBuffer* relocated_buffer
        +relocate(bool branch)
        +preferred_relo_size()
        +correct_final_relo_size()
        +relo_size()
        +origin_start()
        +origin_cursor()
        +origin_off()
        +relocated_start()
        +relocated_cursor()
        +relocated_off()
        +record_relo_start()
    }
```

Sources: [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:110-163]()

## Relocation Process

The relocation process works as follows:

1. Create a relocation context with the original code block
2. Analyze each instruction in the original code
3. For each instruction:
   - Determine if it's position-dependent
   - If yes, replace it with an equivalent sequence that works in the new location
   - If no, copy it unchanged
4. Optionally add a branch to return to the original code
5. Finalize the relocated code

```mermaid
sequenceDiagram
    participant InterceptRouting as "InterceptRouting"
    participant RelocationAPI as "GenRelocateCode"
    participant ReloContext as "relo_ctx_t"
    participant TurboAssembler as "TurboAssembler"
    
    InterceptRouting->>RelocationAPI: GenRelocateCodeAndBranch(buffer, origin, relocated)
    RelocationAPI->>ReloContext: Create context(origin)
    RelocationAPI->>ReloContext: relocate(true)
    ReloContext->>TurboAssembler: Create assembler
    loop For each instruction
        ReloContext->>ReloContext: Analyze instruction type
        alt is branch instruction
            ReloContext->>TurboAssembler: Generate equivalent branch
        else is literal load
            ReloContext->>TurboAssembler: Generate equivalent load
        else is address calculation
            ReloContext->>TurboAssembler: Generate equivalent address calculation
        else is conditional branch
            ReloContext->>TurboAssembler: Generate equivalent conditional branch
        else is regular instruction
            ReloContext->>TurboAssembler: Copy instruction unchanged
        end
    end
    ReloContext->>TurboAssembler: Add branch to original code (if needed)
    ReloContext->>TurboAssembler: Finalize code
    RelocationAPI->>InterceptRouting: Return relocated code
```

Sources: [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:167-334](), [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:336-344]()

## Handling Position-Dependent Instructions

ARM/ARM64 has several types of position-dependent instructions that require special handling during relocation:

### 1. Branch Instructions (B/BL)

Branch instructions like `B` (branch) and `BL` (branch with link) encode relative offsets:

```
B/BL #offset
```

During relocation, these are transformed into:
```
LDR TMP_REG_0, [destination_address]
BR/BLR TMP_REG_0
```

This loads the absolute destination address into a temporary register and jumps to it.

Sources: [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:178-191]()

### 2. Literal Loads (LDR)

Literal loads use PC-relative addressing to load values:

```
LDR Xt, [PC, #offset]
```

These are transformed into:
```
MOV TMP_REG_0, [calculated_address]
LDR Xt, [TMP_REG_0]
```

Sources: [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:193-211]()

### 3. Address Calculation (ADR/ADRP)

`ADR` and `ADRP` instructions calculate addresses relative to the PC:

```
ADR Xd, label   ; Calculate address of label
ADRP Xd, label  ; Calculate page address of label
```

These are replaced with direct moves of the calculated address:
```
MOV Xd, [calculated_address]
```

Sources: [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:212-236]()

### 4. Conditional Branches (B.cond)

Conditional branches like `B.EQ` (branch if equal) are transformed into:
```
B.NOT_COND [skip]  ; Inverted condition
LDR TMP_REG_0, [destination_address]
BR TMP_REG_0
[skip]:
```

This inverts the condition and adds a direct branch to the destination if the original condition is met.

Sources: [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:237-262]()

### 5. Compare and Branch (CBZ/CBNZ)

Compare and branch instructions combine a comparison with a branch:
```
CBZ Xt, label  ; Compare and branch if zero
CBNZ Xt, label ; Compare and branch if not zero
```

These are handled similarly to conditional branches, by inverting the condition and adding a direct branch.

Sources: [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:263-288]()

### 6. Test and Branch (TBZ/TBNZ)

Test and branch instructions test specific bits and branch accordingly:
```
TBZ Xt, #bit, label  ; Test bit and branch if zero
TBNZ Xt, #bit, label ; Test bit and branch if not zero
```

These are also handled by inverting the condition and adding a direct branch.

Sources: [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:289-314]()

## Instruction Type Detection

The system identifies different instruction types using bit pattern matching:

| Instruction Type | Detection Method |
|------------------|------------------|
| B/BL             | `inst_is_b_bl` checks if the instruction matches the unconditional branch pattern |
| LDR (literal)    | `inst_is_ldr_literal` checks if the instruction matches the load register literal pattern |
| ADR              | `inst_is_adr` checks if the instruction matches the ADR pattern |
| ADRP             | `inst_is_adrp` checks if the instruction matches the ADRP pattern |
| B.cond           | `inst_is_b_cond` checks if the instruction matches the conditional branch pattern |
| CBZ/CBNZ         | `inst_is_compare_b` checks if the instruction matches the compare and branch pattern |
| TBZ/TBNZ         | `inst_is_test_b` checks if the instruction matches the test and branch pattern |

Sources: [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:82-108]()

## Integration with Function Hooking

The instruction relocation system is a critical component in Dobby's function hooking process:

```mermaid
flowchart TD
    A["DobbyHook"] --> B["Interceptor::Entry"]
    B --> C["InterceptRouting"]
    C --> D["GenerateTrampoline"]
    C --> E["GenerateRelocatedCode"]
    E --> F["GenRelocateCodeAndBranch"]
    F --> G["relo_ctx_t::relocate"]
    G --> H["Process Instructions"]
    H --> I["Return Relocated Code"]
    I --> E
    E --> J["Active (Apply Code Patch)"]
```

When a function is hooked:

1. `InterceptRouting::GenerateTrampoline` creates a trampoline to redirect execution
2. `InterceptRouting::GenerateRelocatedCode` calls `GenRelocateCodeAndBranch` to relocate the original instructions
3. The relocated code is saved in the `entry->relocated` field
4. The hooking process then patches the original function to jump to the trampoline

Sources: [source/InterceptRouting/InterceptRouting.h:85-101](), [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:336-344]()

## Instruction Relocation API

The public API for ARM/ARM64 instruction relocation consists of two main functions:

1. `GenRelocateCode(void *buffer, CodeMemBlock *origin, CodeMemBlock *relocated, bool branch)`
   - Relocates code from the original location to a new buffer
   - The `branch` parameter determines whether to add a branch back to the original code

2. `GenRelocateCodeAndBranch(void *buffer, CodeMemBlock *origin, CodeMemBlock *relocated)`
   - A convenience wrapper that calls `GenRelocateCode` with `branch=true`

Sources: [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:336-344]()

## Testing Instruction Relocation

Dobby includes a test suite that verifies the correct relocation of various instruction types, including:

- Forward and backward branches (B/BL)
- Compare and branch (CBZ)
- Literal loads (LDR)
- Address calculation (ADR/ADRP)
- Conditional branches (B.cond)
- Test and branch (TBZ)

This ensures that the relocation logic correctly handles all supported instruction types.

Sources: [tests/test_insn_relo_arm64.cpp:1-97]()

---

# Page: x86/x64 Instruction Relocation

# x86/x64 Instruction Relocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/os_arch_features.h](common/os_arch_features.h)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/main.cc](examples/main.cc)
- [source/InstructionRelocation/x64/InstructionRelocationX64.cc](source/InstructionRelocation/x64/InstructionRelocationX64.cc)
- [source/InstructionRelocation/x86/InstructionRelocationX86Shared.cc](source/InstructionRelocation/x86/InstructionRelocationX86Shared.cc)
- [source/InstructionRelocation/x86/InstructionRelocationX86Shared.h](source/InstructionRelocation/x86/InstructionRelocationX86Shared.h)
- [source/InterceptRouting/RoutingPlugin.h](source/InterceptRouting/RoutingPlugin.h)
- [source/PlatformUnifiedInterface/platform.h](source/PlatformUnifiedInterface/platform.h)
- [source/TrampolineBridge/ClosureTrampolineBridge/x64/ClosureTrampolineX64.cc](source/TrampolineBridge/ClosureTrampolineBridge/x64/ClosureTrampolineX64.cc)
- [source/TrampolineBridge/ClosureTrampolineBridge/x86/ClosureTrampolineX86.cc](source/TrampolineBridge/ClosureTrampolineBridge/x86/ClosureTrampolineX86.cc)
- [source/core/assembler/assembler-ia32.h](source/core/assembler/assembler-ia32.h)
- [source/core/assembler/assembler.h](source/core/assembler/assembler.h)
- [source/core/codegen/codegen-x64.h](source/core/codegen/codegen-x64.h)
- [source/dobby/utility_macro.h](source/dobby/utility_macro.h)

</details>



## Purpose and Scope

This document describes the x86/x64 instruction relocation system in Dobby. Instruction relocation is the process of moving machine code instructions from their original location to a new location while preserving their functionality. This is a critical component of the function hooking mechanism, as it allows original instructions to be executed from a different memory location after they've been replaced with a trampoline.

For architecture-specific instruction relocation for ARM/ARM64, see [ARM/ARM64 Instruction Relocation](#5.1).

## Overview of Instruction Relocation

Instruction relocation is necessary because many x86/x64 instructions contain position-dependent elements, such as relative jumps and calls, or RIP-relative addressing in x64. When these instructions are moved to a new location, their encoding must be adjusted to maintain their original behavior.

```mermaid
flowchart TD
    A["Original Function"] --> B["Intercept Entry"]
    B --> C["Instruction Relocation"]
    C --> D["Position-Independent Instructions"]
    C --> E["Position-Dependent Instructions"]
    E --> F["Modify to work at new location"]
    D --> G["Copy to Trampoline"]
    F --> G
    G --> H["Execute Original Code"]
```

Sources: [source/InstructionRelocation/x86/InstructionRelocationX86Shared.cc](), [source/InstructionRelocation/x64/InstructionRelocationX64.cc]()

## Core Components and Architecture

The x86/x64 instruction relocation system consists of several key components that work together to analyze instructions and rewrite them as needed:

```mermaid
classDiagram
    class GenRelocateCodeFixed {
        <<function>>
        Relocates code at a fixed memory address
    }
    
    class GenRelocateSingleX86Insn {
        <<function>>
        Handles relocation of a single instruction
    }
    
    class x86_insn_decode_t {
        <<struct>>
        Decoded instruction information
    }
    
    class CodeMemBuffer {
        <<class>>
        Manages buffer for generated code
    }
    
    GenRelocateCodeFixed --> GenRelocateSingleX86Insn: calls
    GenRelocateSingleX86Insn --> x86_insn_decode_t: uses
    GenRelocateSingleX86Insn --> CodeMemBuffer: writes to
```

Sources: [source/InstructionRelocation/x86/InstructionRelocationX86Shared.cc:11-31](), [source/InstructionRelocation/x64/InstructionRelocationX64.cc:18-67]()

## Relocation Process

The relocation process involves analyzing each instruction in the original code sequence and creating a new sequence that performs the same operation at the new location.

### 1. Initialization and Memory Allocation

Before relocation begins, memory is allocated for the relocated code:

```mermaid
sequenceDiagram
    participant Caller
    participant GenRelocateCode as "GenRelocateCode()"
    participant GenRelocateCodeX86Shared as "GenRelocateCodeX86Shared()"
    participant MemoryAllocator as "gMemoryAllocator"
    
    Caller->>GenRelocateCode: Call with buffer, origin, relocated
    GenRelocateCode->>GenRelocateCodeX86Shared: Forward call
    GenRelocateCodeX86Shared->>GenRelocateCodeX86Shared: Check if relocated memory is allocated
    alt memory not allocated
        GenRelocateCodeX86Shared->>MemoryAllocator: allocExecBlock(expected_size)
        MemoryAllocator-->>GenRelocateCodeX86Shared: Return allocated memory
        GenRelocateCodeX86Shared->>GenRelocateCodeX86Shared: reset relocated with new memory
    end
```

Sources: [source/InstructionRelocation/x86/InstructionRelocationX86Shared.cc:196-216]()

### 2. Per-Instruction Relocation

Each instruction is processed individually, with special handling for position-dependent instructions:

```mermaid
sequenceDiagram
    participant GenRelocateCodeFixed as "GenRelocateCodeFixed()"
    participant GenRelocateSingleX86Insn as "GenRelocateSingleX86Insn()"
    participant InsnDecode as "x86_insn_decode()"
    
    GenRelocateCodeFixed->>GenRelocateCodeFixed: Initialize pointers and offsets
    loop For each instruction in buffer
        GenRelocateCodeFixed->>GenRelocateSingleX86Insn: Relocate single instruction
        GenRelocateSingleX86Insn->>InsnDecode: Decode instruction
        InsnDecode-->>GenRelocateSingleX86Insn: Return decoded instruction info
        
        alt Jump instruction (0x70-0x7F)
            GenRelocateSingleX86Insn->>GenRelocateSingleX86Insn: Handle conditional jump
        else RIP-relative instruction
            GenRelocateSingleX86Insn->>GenRelocateSingleX86Insn: Handle RIP-relative addressing
        else Jump/Call rel32 (0xE8/0xE9)
            GenRelocateSingleX86Insn->>GenRelocateSingleX86Insn: Handle call/jump
        else Other instruction
            GenRelocateSingleX86Insn->>GenRelocateSingleX86Insn: Copy instruction unchanged
        end
        
        GenRelocateSingleX86Insn-->>GenRelocateCodeFixed: Return relocated instruction length
        GenRelocateCodeFixed->>GenRelocateCodeFixed: Update pointers for next instruction
    end
```

Sources: [source/InstructionRelocation/x86/InstructionRelocationX86Shared.cc:32-194](), [source/InstructionRelocation/x64/InstructionRelocationX64.cc:32-42]()

## Handling Different Instruction Types

The instruction relocation system handles various types of x86/x64 instructions differently based on their position dependencies.

### Position-Independent Instructions

Position-independent instructions (like MOV between registers) can be copied without modification.

### Conditional Jumps (jcc rel8)

Conditional jumps with 8-bit offsets require special handling:

```mermaid
flowchart TD
    A["Decode jcc rel8 instruction"] --> B{"Architecture?"}
    B -->|x86| C["Convert to 32-bit offset jcc"]
    B -->|x64| D["Create two-stage jump sequence"]
    D --> E["Stage 1: Short jcc to label"]
    D --> F["Stage 2: jmp to original target"]
```

Sources: [source/InstructionRelocation/x86/InstructionRelocationX86Shared.cc:54-79]()

### RIP-Relative Instructions (x64 only)

RIP-relative instructions in x64 require creating a special sequence:

```mermaid
flowchart TD
    A["Decode RIP-relative instruction"] --> B["Allocate near memory block"]
    B --> C["Generate jmp to that memory block"]
    C --> D["In near memory: recreate instruction"]
    D --> E["Adjust displacement based on new location"]
    D --> F["Add jmp back to relocated code flow"]
```

Sources: [source/InstructionRelocation/x86/InstructionRelocationX86Shared.cc:81-126]()

### Direct Jumps and Calls (jmp/call rel32)

Direct jumps and calls with 32-bit offsets are handled differently depending on architecture:

```mermaid
flowchart TD
    A["Decode jmp/call rel32"] --> B{"Architecture?"}
    B -->|x86| C["Preserve opcode, adjust offset"]
    B -->|x64| D["Convert to indirect jump/call"]
    D --> E["Use FF/15 or FF/25 prefix"]
    D --> F["Emit absolute target address"]
```

Sources: [source/InstructionRelocation/x86/InstructionRelocationX86Shared.cc:142-176]()

## Implementation Details

### GenRelocateCodeFixed Function

This function is the main entry point for relocating a fixed block of code:

```
GenRelocateCodeFixed(buffer, origin, relocated, branch)
```

Parameters:
- `buffer`: Pointer to the original code
- `origin`: Original code block information
- `relocated`: Pre-allocated block for relocated code
- `branch`: Whether to add a branch back to the original code

Process:
1. Set up a TurboAssembler with the fixed address
2. Iterate through each instruction in the buffer
3. Relocate each instruction individually
4. If branch is true, add a jump back to the original code flow
5. Update the origin and relocated blocks with final information

Sources: [source/InstructionRelocation/x64/InstructionRelocationX64.cc:18-67]()

### GenRelocateSingleX86Insn Function

This function handles the relocation of individual instructions:

```
GenRelocateSingleX86Insn(curr_orig_ip, curr_relo_ip, buffer_cursor, assembler, code_buffer, insn, mode)
```

Parameters:
- `curr_orig_ip`: Current address in original code
- `curr_relo_ip`: Current address in relocated code
- `buffer_cursor`: Pointer to current instruction
- `assembler`: Assembler instance
- `code_buffer`: Buffer for emitting code
- `insn`: Structure to hold decoded instruction
- `mode`: 32 or 64 bit mode

The function identifies the instruction type and applies the appropriate relocation strategy.

Sources: [source/InstructionRelocation/x86/InstructionRelocationX86Shared.cc:32-194]()

## Memory Management

The relocation system uses Dobby's memory allocator to manage code memory:

```mermaid
flowchart TD
    A["GenRelocateCodeX86Shared"] --> B{"Relocated memory allocated?"}
    B -->|No| C["gMemoryAllocator.allocExecBlock"]
    C --> D["Set relocated memory"]
    B -->|Yes| D
    D --> E["Call GenRelocateCodeFixed"]
    E --> F{"Return value != 0?"}
    F -->|Yes| G["Increase memory size"]
    G --> H["Reset relocated memory"]
    H --> A
    F -->|No| I["Return success"]
```

If the initial memory allocation is insufficient, the function increases the allocation size and tries again.

Sources: [source/InstructionRelocation/x86/InstructionRelocationX86Shared.cc:196-216]()

## Architecture-Specific Differences

The instruction relocation system handles x86 (32-bit) and x64 (64-bit) architectures differently in several key areas:

| Feature | x86 (32-bit) | x64 (64-bit) |
|---------|--------------|--------------|
| Conditional Jumps | Converts to 32-bit offset form | Creates two-stage jump sequence |
| RIP-relative addressing | N/A (not used in x86) | Creates special sequence with near memory allocation |
| Direct jumps/calls | Preserves opcode, adjusts offset | Converts to indirect jump/call with absolute address |
| Memory model | Use of 32-bit addresses | Use of 64-bit addresses |

Sources: [source/InstructionRelocation/x86/InstructionRelocationX86Shared.cc:54-176]()

## Integration with Dobby Framework

The x86/x64 instruction relocation system is integrated into the Dobby framework as follows:

```mermaid
flowchart TD
    A["DobbyHook() API"] --> B["InterceptRouting"]
    B --> C["InlineHookRouting"]
    C --> D["CreateTrampolineBuffer"]
    D --> E["Instruction Relocation"]
    E --> F["GenRelocateCode"]
    F --> G["GenRelocateCodeX86Shared"]
    G --> H["GenRelocateCodeFixed"]
```

When a function is hooked using Dobby, the instruction relocation system is used to relocate the original instructions to the trampoline, allowing the original function to be called even after it has been hooked.

Sources: [source/InstructionRelocation/x64/InstructionRelocationX64.cc:73-74]()

## Conclusion

The x86/x64 instruction relocation system in Dobby provides a robust mechanism for moving instructions from one memory location to another while preserving their functionality. It handles the complexities of position-dependent code in both 32-bit and 64-bit x86 architectures, making it a critical component of Dobby's function hooking capabilities.

The system's ability to handle various instruction types, particularly the complex RIP-relative addressing mode in x64, demonstrates the depth of analysis and transformation required for reliable code instrumentation on modern x86 platforms.

---

# Page: Trampoline System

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

# Page: Near Branch Trampolines

# Near Branch Trampolines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [include/dobby.h](include/dobby.h)
- [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc](source/InstructionRelocation/arm64/InstructionRelocationARM64.cc)
- [source/InstructionRelocation/x86/InstructionRelocationX86.cc](source/InstructionRelocation/x86/InstructionRelocationX86.cc)
- [source/InterceptRouting/NearBranchTrampoline/NearBranchTrampoline.h](source/InterceptRouting/NearBranchTrampoline/NearBranchTrampoline.h)
- [source/InterceptRouting/NearBranchTrampoline/near_trampoline_arm64.cc](source/InterceptRouting/NearBranchTrampoline/near_trampoline_arm64.cc)
- [source/MemoryAllocator/NearMemoryAllocator.h](source/MemoryAllocator/NearMemoryAllocator.h)
- [source/TrampolineBridge/Trampoline/trampoline_arm64.cc](source/TrampolineBridge/Trampoline/trampoline_arm64.cc)
- [source/dobby.cpp](source/dobby.cpp)
- [tests/test_insn_relo_arm64.cpp](tests/test_insn_relo_arm64.cpp)

</details>



Near Branch Trampolines are a key optimization technique in Dobby that improve performance by generating more efficient code for function hooks when the target function is within branch instruction range. This page explains how Near Branch Trampolines work, their implementation details, and how they integrate with the rest of the Dobby framework.

For information about other trampoline types, see [Closure Trampolines](#6.2).

## Purpose and Benefits

Near Branch Trampolines optimize the hooking process by taking advantage of direct branch instructions when the target address is within the architectural branch range limit. This provides several benefits:

1. **Reduced Instruction Count**: Using a single branch instruction instead of a longer sequence
2. **Better Performance**: Fewer instructions means faster execution
3. **Smaller Memory Footprint**: Less code generated for each hook

When a hook target is close enough, Dobby can use a direct branch instruction (like `b` on ARM64) instead of a more complex sequence involving register loading and indirect branching.

Sources: [source/InterceptRouting/NearBranchTrampoline/near_trampoline_arm64.cc:50-70](), [CMakeLists.txt:19-21]()

## Architecture Overview

```mermaid
flowchart TD
    A["Hook Request"] --> B{"Is NearBranch Enabled?"}
    B -->|"Yes"| C{"Target within\nbranch range?"}
    B -->|"No"| D["Use Normal Trampoline"]
    C -->|"Yes"| E["Direct Branch\nTrampoline"]
    C -->|"No"| F["Forward Trampoline"]
    F --> G["B to Forward Trampoline"]
    G --> H["LDR + BR to Target"]
    E --> I["B to Target"]
    D --> J["AdrpAdd + BR or\nLDR + BR Trampoline"]
```

Near Branch Trampolines function as part of the overall trampoline system in Dobby, which is responsible for redirecting execution flow from original functions to hook handlers. The system checks if the target is within branch range and uses either a direct branch or a forward trampoline as needed.

Sources: [source/InterceptRouting/NearBranchTrampoline/near_trampoline_arm64.cc:50-78](), [source/dobby.cpp:40-43]()

## Implementation Details

### Enabling Near Branch Trampolines

Near Branch Trampolines are enabled by default in Dobby but can be controlled via the configuration option:

```mermaid
flowchart LR
    A["NearBranch CMake Option"] -->|"default: ON"| B["g_enable_near_trampoline"]
    C["dobby_set_near_trampoline()"] --> B
    D["dobby_set_options()"] --> C
    B --> E["InterceptRouting System"]
```

You can enable or disable this feature programmatically using the public API:

```cpp
// Enable/disable near branch trampolines
dobby_set_near_trampoline(bool enable);

// Combined with custom memory allocation
dobby_set_options(bool enable_near_trampoline, 
                 dobby_alloc_near_code_callback_t alloc_near_code_callback);
```

Sources: [include/dobby.h:141-148](), [source/InterceptRouting/NearBranchTrampoline/NearBranchTrampoline.h:8-13](), [CMakeLists.txt:21]()

### ARM64 Implementation

On ARM64, the near branch trampoline uses the `b` instruction which has a range of ±128MB. When the target is beyond this range, a fast forward trampoline is used.

```mermaid
flowchart TD
    subgraph "Near Trampoline Generation"
        A["GenerateNearTrampolineBuffer()"] --> B{"Target within\n±128MB?"}
        B -->|"Yes"| C["Generate B Instruction\nTRAMPOLINE_ARM64_B_XXX"]
        B -->|"No"| D["GenerateFastForwardTrampoline()"]
        D --> E["Allocate Near Memory\nNearMemoryAllocator"]
        E --> F["Generate LDR+BR Sequence\nFORWARD_TRAMPOLINE_ARM64"]
        F --> G["Generate B to Forward Trampoline\nTRAMPOLINE_ARM64_B_XXX_AND_FORWARD_TRAMP"]
    end
```

The forward trampoline, when needed, is implemented as follows:

1. Allocate memory near the source address within branch range
2. Generate a sequence of instructions:
   ```
   ldr TMP_REG_0, #8   ; Load destination address
   br TMP_REG_0        ; Branch to destination
   .quad destination   ; 64-bit destination address
   ```

Sources: [source/InterceptRouting/NearBranchTrampoline/near_trampoline_arm64.cc:22-48](), [source/InterceptRouting/NearBranchTrampoline/near_trampoline_arm64.cc:51-78]()

### Near Memory Allocation

The Near Memory Allocator is a critical component for near branch trampolines. It's responsible for finding and allocating memory close to a specific address, ensuring that the branch instruction's range limitations can be satisfied.

```mermaid
flowchart TD
    A["allocNearCodeBlock()"] --> B{"Custom Allocator\nRegistered?"}
    B -->|"Yes"| C["Call Custom Allocator"]
    B -->|"No"| D["Calculate Search Range"]
    D --> E["allocNearBlock()"]
    E --> F{"Try Existing\nAllocators"}
    F -->|"Success"| G["Return Block"]
    F -->|"Fail"| H{"Search Unused\nPages"}
    H -->|"Success"| I["Create New Allocator"]
    I --> J["Try Again with\nNew Allocator"]
    H -->|"Fail"| K{"Search Unused\nCode Gaps"}
    K -->|"Success"| L["Return Block"]
    K -->|"Fail"| M["Return Empty"]
```

The allocator uses a three-step strategy:
1. Try to allocate from existing allocators that have memory near the target
2. Look for unused pages between memory regions
3. Search for unused code gaps within executable memory regions

You can also provide a custom memory allocation callback for more control:

```cpp
typedef addr_t (*dobby_alloc_near_code_callback_t)(uint32_t size, addr_t pos, size_t range);
void dobby_register_alloc_near_code_callback(dobby_alloc_near_code_callback_t handler);
```

Sources: [source/MemoryAllocator/NearMemoryAllocator.h:41-149](), [include/dobby.h:144-146]()

## Instruction Relocation Support

For Near Branch Trampolines to work correctly with different types of instructions, Dobby includes an instruction relocation system that handles various types of branch, load, and address-related instructions.

When relocating instructions for ARM64, the system must handle:
- Direct branches (`b`, `bl`)
- Conditional branches (`b.cond`)
- Compare and branch (`cbz`, `cbnz`)
- Test and branch (`tbz`, `tbnz`)
- Literal loads (`ldr x0, =label`)
- Address calculations (`adr`, `adrp`)

The relocation system converts these instructions to equivalent sequences that work correctly with the trampoline mechanism.

```mermaid
flowchart LR
    A["Original Instruction"] --> B{"Instruction Type"}
    B -->|"B/BL"| C["Generate LDR+BR/BLR"]
    B -->|"LDR Literal"| D["Generate MOV+LDR"]
    B -->|"ADR/ADRP"| E["Generate MOV"]
    B -->|"B.cond"| F["Generate Inverted Condition+Branch"]
    B -->|"CBZ/CBNZ"| G["Generate Inverted Compare+Branch"]
    B -->|"TBZ/TBNZ"| H["Generate Inverted Test+Branch"]
    B -->|"Other"| I["Copy Original Instruction"]
```

Sources: [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:164-334](), [tests/test_insn_relo_arm64.cpp:1-97]()

## Cross-Architecture Support

While this page focuses on ARM64, Near Branch Trampolines are also supported on x86/x64 architectures. On these platforms, they are automatically enabled because the relative jumps are more efficient:

```cpp
if (PROCESSOR.X86_64 OR PROCESSOR.X86)
  set(NearBranch ON)
endif ()
```

Each architecture implements the trampolines differently:
- ARM64: Uses the `b` instruction with ±128MB range
- x86/x64: Uses relative jump instructions with different ranges based on the instruction used

Sources: [CMakeLists.txt:198-200](), [source/InstructionRelocation/x86/InstructionRelocationX86.cc:16-70]()

## Usage and Configuration

To use Near Branch Trampolines in your project:

1. **CMake Configuration**: By default, Near Branch Trampolines are enabled in the build configuration
   ```cmake
   option(NearBranch "Enable near branch trampoline" ON)
   ```

2. **Runtime Control**: You can enable/disable at runtime
   ```cpp
   // Simple enable/disable
   dobby_set_near_trampoline(true);
   
   // With custom memory allocation
   dobby_set_options(true, my_custom_allocator);
   ```

3. **Custom Memory Allocation**: For more control over memory allocation
   ```cpp
   addr_t my_custom_allocator(uint32_t size, addr_t pos, size_t range) {
       // Custom allocation logic
       return allocated_address;
   }
   dobby_register_alloc_near_code_callback(my_custom_allocator);
   ```

Sources: [include/dobby.h:142-148](), [source/dobby.cpp:40-43](), [CMakeLists.txt:21]()

## Advantages and Limitations

### Advantages

1. **Performance**: Faster execution by reducing instruction count
2. **Code Size**: Smaller trampolines mean less memory usage
3. **Simplicity**: Direct branches are simpler than indirect ones

### Limitations

1. **Range Restrictions**: Only works when target is within branch range
2. **Architecture Dependency**: Implementation details vary by architecture
3. **Memory Allocation Challenges**: Finding suitable memory near the target may fail

When the target is outside range and near memory allocation fails, Dobby automatically falls back to using normal trampolines with no performance loss other than the overhead of attempting the optimization.

Sources: [source/InterceptRouting/NearBranchTrampoline/near_trampoline_arm64.cc:22-48](), [source/TrampolineBridge/Trampoline/trampoline_arm64.cc:15-45]()

## Integration with Dobby Framework

Near Branch Trampolines are integrated into the core Dobby framework as an optional optimization. The `NearBranchTrampolinePlugin` class interfaces with the `InterceptRouting` system to provide this functionality.

```mermaid
flowchart TD
    subgraph "Dobby Framework"
        A["DobbyHook()"] --> B["Interceptor"]
        B --> C["InterceptRouting"]
        C --> D["InlineHookRouting"]
        D --> E{"Near Branch\nEnabled?"}
        E -->|"Yes"| F["NearBranchTrampoline"]
        E -->|"No"| G["Standard Trampoline"]
        F -->|"Success"| H["Apply Hook"]
        G --> H
        F -->|"Fail"| G
    end
```

When using `DobbyHook()`, the system:
1. Checks if Near Branch Trampolines are enabled
2. If enabled, tries to generate a near branch trampoline
3. If generation fails or near branch is disabled, falls back to standard trampolines
4. Applies the hook using the selected trampoline type

Sources: [source/dobby.cpp:40-43](), [source/InterceptRouting/NearBranchTrampoline/NearBranchTrampoline.h:6-13]()

## Conclusion

Near Branch Trampolines represent an important optimization in Dobby's hooking system, enabling more efficient function hooks when target functions are within branch range. By leveraging architecture-specific branch instructions and sophisticated memory allocation techniques, Dobby can generate smaller, faster trampolines that improve overall performance.

The system gracefully degrades to standard trampolines when the optimization cannot be applied, ensuring reliable operation across a wide variety of scenarios.

---

# Page: Closure Trampolines

# Closure Trampolines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/hex_log.h](common/hex_log.h)
- [common/linear_allocator.h](common/linear_allocator.h)
- [common/pac_kit.h](common/pac_kit.h)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/main.cc](examples/main.cc)
- [source/Backend/UserMode/MultiThreadSupport/ThreadSupport.h](source/Backend/UserMode/MultiThreadSupport/ThreadSupport.h)
- [source/InstructionRelocation/x64/InstructionRelocationX64.cc](source/InstructionRelocation/x64/InstructionRelocationX64.cc)
- [source/InstructionRelocation/x86/InstructionRelocationX86Shared.cc](source/InstructionRelocation/x86/InstructionRelocationX86Shared.cc)
- [source/InstructionRelocation/x86/InstructionRelocationX86Shared.h](source/InstructionRelocation/x86/InstructionRelocationX86Shared.h)
- [source/InstructionRelocation/x86/x86_insn_decode/x86_insn_decode.h](source/InstructionRelocation/x86/x86_insn_decode/x86_insn_decode.h)
- [source/InterceptRouting/InstrumentRouting/instrument_routing_handler.cpp](source/InterceptRouting/InstrumentRouting/instrument_routing_handler.cpp)
- [source/MemoryAllocator/MemoryAllocator.h](source/MemoryAllocator/MemoryAllocator.h)
- [source/TrampolineBridge/ClosureTrampolineBridge/arm64/ClosureTrampolineARM64.cc](source/TrampolineBridge/ClosureTrampolineBridge/arm64/ClosureTrampolineARM64.cc)
- [source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_bridge_arm64.cc](source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_bridge_arm64.cc)
- [source/TrampolineBridge/ClosureTrampolineBridge/x64/ClosureTrampolineX64.cc](source/TrampolineBridge/ClosureTrampolineBridge/x64/ClosureTrampolineX64.cc)
- [source/TrampolineBridge/ClosureTrampolineBridge/x86/ClosureTrampolineX86.cc](source/TrampolineBridge/ClosureTrampolineBridge/x86/ClosureTrampolineX86.cc)
- [source/core/assembler/assembler-ia32.h](source/core/assembler/assembler-ia32.h)
- [source/core/codegen/codegen-x64.h](source/core/codegen/codegen-x64.h)

</details>



## Overview

Closure Trampolines are specialized code blocks in the Dobby framework that carry additional data with them during function interception. They are an essential component of Dobby's trampoline system, providing a mechanism to associate context data with execution redirection.

Unlike [Near Branch Trampolines](#6.1) which simply redirect execution flow, Closure Trampolines carry payloads (data and handlers) that can be accessed during the hook execution. This provides the ability to maintain state and execute custom handlers when redirecting code execution.

Sources: [source/TrampolineBridge/ClosureTrampolineBridge/x64/ClosureTrampolineX64.cc](), [source/TrampolineBridge/ClosureTrampolineBridge/arm64/ClosureTrampolineARM64.cc]()

## Architecture

### Position in Dobby Framework

Closure Trampolines are a crucial part of Dobby's trampoline bridge system. They enable the framework to carry context between the original function and the hook handler.

```mermaid
graph TD
    A["Core Hooking Engine"] --> B["InterceptRouting"]
    B --> C["InlineHookRouting"]
    B --> D["InstrumentRouting"]
    
    C --> E["TrampolineBridge"]
    D --> E
    
    E --> F["ClosureTrampolineBridge"]
    E --> G["NearBranchTrampoline"]
    
    F --> H["ClosureTrampoline"]
    F --> I["ClosureBridgeHandler"]
    
    H --> J["Architecture-specific implementations"]
    J --> K["ARM64 Implementation"]
    J --> L["X64 Implementation"]
    J --> M["X86 Implementation"]
    
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [source/TrampolineBridge/ClosureTrampolineBridge/arm64/ClosureTrampolineARM64.cc](), [source/TrampolineBridge/ClosureTrampolineBridge/x64/ClosureTrampolineX64.cc](), [source/TrampolineBridge/ClosureTrampolineBridge/x86/ClosureTrampolineX86.cc]()

### Closure Trampoline Components

```mermaid
classDiagram
    class ClosureTrampoline {
        +buffer: CodeMemBlock
        +carry_data: void*
        +carry_handler: void*
        +type: int
        +addr(): addr_t
        +size(): size_t
    }

    class CodeMemBlock {
        +addr(): addr_t
        +size: size_t
        +reset(addr_t, size_t): void
    }

    class ClosureBridge {
        +closure_bridge_addr: void*
        +closure_bridge_init(): void
    }

    ClosureTrampoline --> CodeMemBlock: contains
    ClosureTrampoline ..> ClosureBridge: uses
```

Sources: [source/TrampolineBridge/ClosureTrampolineBridge/arm64/ClosureTrampolineARM64.cc:16-18](), [source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_bridge_arm64.cc:16-22]()

## Implementation

### General Structure

A Closure Trampoline consists of:

1. **Trampoline Code**: Architecture-specific assembly code that preserves context
2. **Carry Data**: A pointer to data that the trampoline carries with it
3. **Carry Handler**: A function pointer that will be called by the closure bridge

When a Closure Trampoline is executed, it:
1. Saves necessary registers/state
2. Passes control to the closure bridge along with its carried data
3. The closure bridge invokes the carry handler
4. Control returns to the trampoline which restores state and jumps to the next destination

### Generation Process

```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant Generator as "GenerateClosureTrampoline()"
    participant MemAllocator as "Memory Allocator"
    participant Bridge as "Closure Bridge"
    
    Caller->>Generator: request with carry_data, carry_handler
    Generator->>Bridge: check/initialize closure_bridge_addr
    Generator->>MemAllocator: allocate executable memory block
    MemAllocator-->>Generator: return CodeMemBlock
    Generator->>Generator: generate trampoline code
    Generator->>Generator: embed carry_data and bridge_addr pointers
    Generator->>Caller: return ClosureTrampoline
```

Sources: [source/TrampolineBridge/ClosureTrampolineBridge/x64/ClosureTrampolineX64.cc:16-64](), [source/TrampolineBridge/ClosureTrampolineBridge/arm64/ClosureTrampolineARM64.cc:15-77]()

### Architecture-Specific Implementations

Closure Trampolines are implemented differently for each supported architecture due to different register conventions and assembly requirements.

#### ARM64 Implementation

In ARM64, the trampoline:
1. Saves the link register (x30)
2. Stores the closure trampoline pointer on the stack
3. Loads and branches to the closure bridge address
4. On return, restores the link register and branches to the returned address in TMP_REG_0

```
Trampoline code structure:
- Prologue: allocate stack, store link register
- Store closure trampoline data pointer
- Load and branch to closure bridge
- Epilogue: restore link register
- Branch to next hop address returned in TMP_REG_0
```

Sources: [source/TrampolineBridge/ClosureTrampolineBridge/arm64/ClosureTrampolineARM64.cc:22-74]()

#### X64 Implementation

In X64, the trampoline uses a more compact form:
1. Pushes the closure trampoline pointer onto the stack
2. Jumps to the closure bridge address
3. Contains embedded data for the closure trampoline and closure bridge addresses

```
Assembly structure:
- Push RIP-relative value (closure trampoline pointer)
- Jump to RIP-relative address (closure bridge)
- Embedded closure trampoline pointer data
- Embedded closure bridge address data
```

Sources: [source/TrampolineBridge/ClosureTrampolineBridge/x64/ClosureTrampolineX64.cc:23-63]()

## Closure Bridge

The Closure Bridge is a shared component that all Closure Trampolines jump to. It provides the common implementation for:

1. Saving all necessary registers (creating a complete processor context)
2. Retrieving the closure trampoline data from the stack
3. Calling the appropriate handler function
4. Restoring all registers
5. Returning to the trampoline with the next hop address

### Register Context Handling

The closure bridge saves the full register context, including:
- General-purpose registers
- Floating-point registers
- Stack pointer

This allows hook handlers to inspect and modify the complete CPU state before returning to execution.

```mermaid
sequenceDiagram
    participant Trampoline as "Closure Trampoline"
    participant Bridge as "Closure Bridge"
    participant Handler as "Common Bridge Handler"
    participant UserCallback as "User Defined Handler"
    
    Trampoline->>Bridge: Jump with trampoline pointer
    Bridge->>Bridge: Save all registers
    Bridge->>Bridge: Prepare arguments (context + data)
    Bridge->>Handler: Call common_closure_bridge_handler
    Handler->>Handler: Extract carry_data and carry_handler
    Handler->>UserCallback: Invoke with register context
    UserCallback-->>Handler: Return next_hop address
    Handler-->>Bridge: Return next_hop address
    Bridge->>Bridge: Restore all registers
    Bridge-->>Trampoline: Return with next_hop in TMP_REG
    Trampoline->>Trampoline: Branch to next_hop
```

Sources: [source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_bridge_arm64.cc:16-149]()

## Memory Management

Closure Trampolines use Dobby's memory allocation system to allocate executable memory for the trampoline code. This involves:

1. Using `gMemoryAllocator.allocExecBlock()` to allocate executable memory
2. Using `DobbyCodePatch()` to write the generated code to memory
3. Managing the trampoline's lifecycle through the `ClosureTrampoline` object

The memory is allocated from the `MemoryAllocator` subsystem, which is responsible for managing executable and non-executable memory.

Sources: [source/MemoryAllocator/MemoryAllocator.h:62-104](), [source/TrampolineBridge/ClosureTrampolineBridge/arm64/ClosureTrampolineARM64.cc:35-36]()

## Usage Examples

### Function Instrumentation

Closure Trampolines are used in Dobby's instrumentation routing to carry the interceptor entry data when instrumenting functions:

```mermaid
graph TD
    A["DobbyInstrument() call"] --> B["InstrumentRouting::Prepare()"]
    B --> C["GenerateClosureTrampoline()"]
    C --> D["Create trampoline with instrument_routing_dispatch as handler"]
    D --> E["Patch original function with trampoline"]
    
    F["Function call"] --> G["Closure Trampoline"]
    G --> H["Closure Bridge"]
    H --> I["instrument_routing_dispatch"]
    I --> J["User's instrument callback"]
    J --> K["Original function"]
```

Sources: [source/InterceptRouting/InstrumentRouting/instrument_routing_handler.cpp:8-17]()

## Platform Support

Closure Trampolines support multiple architectures with platform-specific implementations:

| Architecture | Implementation File |
|--------------|---------------------|
| ARM64 | ClosureTrampolineARM64.cc |
| X64 | ClosureTrampolineX64.cc |
| X86/IA32 | ClosureTrampolineX86.cc |

Each implementation handles the architecture-specific details of saving/restoring registers and transferring control, but they all follow the same general pattern of operation.

Sources: [source/TrampolineBridge/ClosureTrampolineBridge/arm64/ClosureTrampolineARM64.cc](), [source/TrampolineBridge/ClosureTrampolineBridge/x64/ClosureTrampolineX64.cc](), [source/TrampolineBridge/ClosureTrampolineBridge/x86/ClosureTrampolineX86.cc]()

## Closure Trampolines vs Near Branch Trampolines

Closure Trampolines differ from [Near Branch Trampolines](#6.1) in several key ways:

| Feature | Closure Trampolines | Near Branch Trampolines |
|---------|---------------------|-------------------------|
| Purpose | Carry data with redirection | Simple execution redirection |
| Complexity | Higher (full register context) | Lower (direct branch) |
| Memory Usage | Higher | Lower |
| Flexibility | Can execute arbitrary handlers | Primarily for branching |
| Register Preservation | Full context preservation | Minimal preservation |
| Use Cases | Instrumentation, complex hooks | Simple function replacement |

Sources: All referenced files

## Summary

Closure Trampolines are a powerful mechanism in Dobby that allow function hooking with data context. They create a bridge between the intercepted function and the hook handler, carrying data and preserving the complete CPU context during the transition. This enables sophisticated hooking scenarios where the handler needs access to both the original CPU state and additional context information.

---

# Page: Code Patching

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

# Page: User Mode Code Patching

# User Mode Code Patching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/mmap_file_util.h](common/mmap_file_util.h)
- [external/logging/logging.cc](external/logging/logging.cc)
- [external/logging/logging/logging.h](external/logging/logging/logging.h)
- [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc](source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc)
- [source/Backend/UserMode/ExecMemory/code-patch-tool-posix.cc](source/Backend/UserMode/ExecMemory/code-patch-tool-posix.cc)
- [source/Backend/UserMode/UnifiedInterface/platform-posix.cc](source/Backend/UserMode/UnifiedInterface/platform-posix.cc)
- [source/MemoryAllocator/CodeMemBuffer.h](source/MemoryAllocator/CodeMemBuffer.h)
- [source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_bridge_arm64.asm](source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_bridge_arm64.asm)
- [source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_trampoline_arm64.asm](source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_trampoline_arm64.asm)
- [source/core/arch/x64/registers-x64.h](source/core/arch/x64/registers-x64.h)

</details>



This document covers the implementation and mechanisms of code patching in user-mode applications within the Dobby framework. Code patching is a fundamental operation that enables dynamic modification of executable code at runtime, which serves as the foundation for function hooking and interception capabilities. For information about kernel mode code patching, see [Kernel Mode Code Patching](#7.2).

## Overview

Code patching is the process of directly modifying executable instructions in memory while a program is running. In Dobby, this operation is encapsulated in the `DobbyCodePatch` function, which handles the complex platform-specific requirements for safely modifying executable memory regions.

```mermaid
graph TD
    A["Application Code"] --> B["DobbyCodePatch API"]
    B --> C{"Platform Detection"}
    C -->|"Darwin (macOS/iOS)"| D["Darwin Implementation"]
    C -->|"Android/Linux"| E["POSIX Implementation"]
    D --> F["Memory Protection Modification"]
    E --> F
    F --> G["Code Replacement"]
    G --> H["Restore Memory Protection"]
    H --> I["Clear Instruction Cache"]
    I --> J["Modified Code Execution"]
```

Sources: [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc](), [source/Backend/UserMode/ExecMemory/code-patch-tool-posix.cc]()

## The DobbyCodePatch API

The primary interface for code patching is the `DobbyCodePatch` function, which is exposed as part of Dobby's public API.

```
PUBLIC int DobbyCodePatch(void *address, uint8_t *buffer, uint32_t buffer_size);
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| address | void* | Target address where code should be patched |
| buffer | uint8_t* | Buffer containing the new code to write |
| buffer_size | uint32_t | Size of the buffer in bytes |

### Return Value

Returns 0 on success or -1 if an error occurs.

Sources: [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc:40-171](), [source/Backend/UserMode/ExecMemory/code-patch-tool-posix.cc:10-35]()

## Implementation Details

The implementation of `DobbyCodePatch` varies by platform to accommodate the different memory protection mechanisms and system calls available on each operating system.

### Memory Page Management

Code patching operates at the level of memory pages, which are fixed-size blocks of memory managed by the operating system. When patching code, the function must:

1. Identify which page(s) contain the code to be modified
2. Change memory protection to allow writing
3. Perform the actual code replacement
4. Restore appropriate memory protection
5. Ensure cache coherency

```mermaid
sequenceDiagram
    participant App as "Application"
    participant DCP as "DobbyCodePatch"
    participant MP as "Memory Protection"
    participant CC as "Cache Coherency"
    
    App->>DCP: Call with address, new code, size
    DCP->>DCP: Calculate page boundaries
    DCP->>MP: Change page protection to writable
    Note over MP: Platform-specific method
    MP-->>DCP: Protection changed
    DCP->>DCP: Copy new code to target address
    DCP->>MP: Restore original protection
    MP-->>DCP: Protection restored
    DCP->>CC: Clear instruction cache
    CC-->>DCP: Cache cleared
    DCP-->>App: Return success
```

Sources: [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc:40-171](), [source/Backend/UserMode/ExecMemory/code-patch-tool-posix.cc:10-35]()

### Cross-Page Boundary Handling

When the code to be patched crosses page boundaries, special handling is required to ensure both pages are properly modified:

```mermaid
graph TD
    A["Check if code crosses page boundary"] -->|"Yes"| B["Split into two operations"]
    B --> C["Patch first page"]
    B --> D["Patch second page"]
    A -->|"No"| E["Patch single page"]
    C --> F["Return success only if both succeed"]
    D --> F
    E --> G["Return operation result"]
    F --> G
```

The implementation handles this scenario by recursively calling `DobbyCodePatch` for each affected page:

```
// cross over page
if ((addr_t)address + buffer_size > patch_page + page_size) {
  void *address_a = address;
  uint8_t *buffer_a = buffer;
  uint32_t buffer_size_a = (patch_page + page_size - (addr_t)address);
  auto ret = DobbyCodePatch(address_a, buffer_a, buffer_size_a);
  if (ret == -1) {
    return ret;
  }

  void *address_b = (void *)((addr_t)address + buffer_size_a);
  uint8_t *buffer_b = buffer + buffer_size_a;
  uint32_t buffer_size_b = buffer_size - buffer_size_a;
  ret = DobbyCodePatch(address_b, buffer_b, buffer_size_b);
  return ret;
}
```

Sources: [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc:49-64]()

## Platform-Specific Implementations

### Darwin (macOS/iOS)

On Darwin platforms, code patching is more complex due to the need to handle memory protection in a way that works with the tighter security restrictions.

The Darwin implementation uses the Mach VM APIs for memory protection management:

1. It first identifies the page that needs modification
2. Changes the page protection to allow writing using `vm_protect_fn` API
3. Copies the new code
4. Restores the original protection
5. Clears the instruction cache

The implementation supports two approaches:
- Memory remapping (disabled by default)
- Direct memory modification with protection changes

Sources: [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc:67-168]()

### POSIX (Linux/Android)

The POSIX implementation is more straightforward, using the standard `mprotect` system call to change memory protection:

```
mprotect((void *)patch_page, page_size, PROT_READ | PROT_WRITE | PROT_EXEC);
memcpy(address, buffer, buffer_size);
mprotect((void *)patch_page, page_size, PROT_READ | PROT_EXEC);
```

This implementation also handles cross-page boundaries by ensuring protection is changed for all affected pages.

Sources: [source/Backend/UserMode/ExecMemory/code-patch-tool-posix.cc:10-35]()

## Instruction Cache Clearing

After modifying executable code in memory, it's essential to clear the instruction cache to ensure the CPU fetches the new instructions rather than using cached versions. Dobby provides a platform-unified function for this:

```
ClearCache(address, (void *)((addr_t)address + buffer_size));
```

This function ensures cache coherency on all supported architectures.

Sources: [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc:168](), [source/Backend/UserMode/ExecMemory/code-patch-tool-posix.cc:32]()

## Integration with Function Hooking

Code patching serves as the fundamental mechanism enabling Dobby's function hooking capability. When hooking a function, the system needs to:

1. Generate trampoline code
2. Patch the original function's prologue to redirect to the trampoline
3. Ensure the original function can still be called from the hook

```mermaid
graph TD
    subgraph "Function Hooking Process"
        A["DobbyHook API"] --> B["InterceptRouting"]
        B --> C["Generate Trampoline"]
        C --> D["DobbyCodePatch"]
        D --> E["Apply Redirection"]
    end
    
    subgraph "Memory Operations"
        D --> F["Change Memory Protection"]
        F --> G["Copy New Instructions"]
        G --> H["Restore Protection"]
        H --> I["Clear Instruction Cache"]
    end
    
    style D fill:#f9f,stroke:#333,stroke-width:2px
```

The code patching system is designed to work with both direct function replacements and more complex instrumentation scenarios where original function execution must be preserved.

Sources: [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc](), [source/Backend/UserMode/ExecMemory/code-patch-tool-posix.cc]()

## Error Handling

The code patching implementation includes error handling to catch failures in memory operations. In the Darwin implementation, Mach kernel return values are checked using the `KERN_RETURN_ERROR` macro:

```
#define KERN_RETURN_ERROR(kr, failure)                                                                                 \
  do {                                                                                                                 \
    if (kr != KERN_SUCCESS) {                                                                                          \
      ERROR_LOG("mach error: %s", mach_error_string(kr));                                                              \
      return failure;                                                                                                  \
    }                                                                                                                  \
  } while (0);
```

This ensures that any failures in memory operations are properly logged and propagated to the caller.

Sources: [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc:15-21]()

## Security Considerations

When patching code in memory, several security considerations must be addressed:

1. **Code Signing**: On platforms with strict code signing (like iOS), code patching may require specific entitlements or may be restricted
2. **Memory Protection**: Temporarily changing memory to be writable introduces potential security risks
3. **Thread Safety**: Patching code while it is being executed by other threads can lead to race conditions

Dobby's implementation attempts to minimize these risks by:
- Keeping the memory writable for the shortest possible time
- Ensuring cache coherency after modifications
- Providing atomic operations where possible

Sources: [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc](), [source/Backend/UserMode/ExecMemory/code-patch-tool-posix.cc]()

## Usage Examples

The `DobbyCodePatch` function is typically not called directly by users but is instead used internally by higher-level APIs like `DobbyHook`. However, it can be used directly for specialized cases where precise control over code modification is required.

Example usage pattern:

```c
uint8_t new_code[] = { 0x90, 0x90, 0x90 }; // NOP instructions
int result = DobbyCodePatch(function_address, new_code, sizeof(new_code));
if (result != 0) {
    // Handle error
}
```

Remember that when patching code, you must have a deep understanding of the target architecture's instruction set to ensure valid code generation.

---

# Page: Kernel Mode Code Patching

# Kernel Mode Code Patching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/Backend/KernelMode/ExecMemory/clear-cache-tool-all.c](source/Backend/KernelMode/ExecMemory/clear-cache-tool-all.c)
- [source/Backend/KernelMode/ExecMemory/code-patch-tool-darwin.cc](source/Backend/KernelMode/ExecMemory/code-patch-tool-darwin.cc)
- [source/Backend/KernelMode/PlatformUtil/Darwin/ProcessRuntimeUtility.cc](source/Backend/KernelMode/PlatformUtil/Darwin/ProcessRuntimeUtility.cc)
- [source/Backend/KernelMode/UnifiedInterface/platform-darwin.cc](source/Backend/KernelMode/UnifiedInterface/platform-darwin.cc)

</details>



## Purpose and Scope

This document covers Dobby's implementation of code patching in kernel mode environments, specifically focusing on how the framework modifies executable code in kernel memory. This is a specialized subsystem that extends Dobby's code modification capabilities to kernel space, which is subject to different constraints and security models than user space code patching. For information about user mode code patching, see [User Mode Code Patching](#7.1).

## Architecture Overview

Kernel mode code patching in Dobby is implemented as a specialized backend system that provides the necessary functionality to modify code in protected kernel memory. The current implementation primarily focuses on Darwin-based systems (macOS/iOS).

```mermaid
graph TD
    A["Dobby Core API"] --> B["Code Patching System"]
    B --> C["User Mode Code Patching"]
    B --> D["Kernel Mode Code Patching"]
    
    D --> E["Platform-Specific Implementations"]
    E --> F["Darwin Kernel Patching"]
    
    F --> G["code-patch-tool-darwin.cc"]
    F --> H["ProcessRuntimeUtility.cc"]
    F --> I["platform-darwin.cc"]
    
    D --> J["Common Utilities"]
    J --> K["clear-cache-tool-all.c"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style D stroke-width:2px
```

Sources: [source/Backend/KernelMode/ExecMemory/code-patch-tool-darwin.cc](), [source/Backend/KernelMode/PlatformUtil/Darwin/ProcessRuntimeUtility.cc](), [source/Backend/KernelMode/UnifiedInterface/platform-darwin.cc](), [source/Backend/KernelMode/ExecMemory/clear-cache-tool-all.c]()

## Darwin Kernel Mode Patching

The Darwin (macOS/iOS) implementation of kernel mode code patching in Dobby provides mechanisms to modify protected kernel memory regions. This implementation is structured around several key components that work together to safely patch kernel code.

```mermaid
graph TD
    A["Darwin Kernel Mode Patching"] --> B["code-patch-tool-darwin.cc"]
    A --> C["ProcessRuntimeUtility.cc"]
    A --> D["platform-darwin.cc"]
    
    B --> E["Memory Permission Management"]
    B --> F["Code Patching Logic"]
    
    C --> G["Process Information Retrieval"]
    C --> H["Runtime Environment Detection"]
    
    D --> I["Platform Abstraction Layer"]
    D --> J["OS-Specific Function Mapping"]
    
    E --> K["Temporary Permission Modification"]
    F --> L["Atomic Memory Manipulation"]
    
    style A stroke-width:2px
```

Sources: [source/Backend/KernelMode/ExecMemory/code-patch-tool-darwin.cc](), [source/Backend/KernelMode/PlatformUtil/Darwin/ProcessRuntimeUtility.cc](), [source/Backend/KernelMode/UnifiedInterface/platform-darwin.cc]()

## Core Components

### ExecMemory Subsystem

The ExecMemory subsystem provides the fundamental capabilities needed to modify executable code in kernel memory. This includes handling of memory permissions, code modification, and instruction cache invalidation.

#### Code Patching Tool

The `code-patch-tool-darwin.cc` file implements Darwin-specific functionality for patching code in kernel memory. This component is responsible for:

1. Managing memory protection flags
2. Writing to protected memory regions
3. Ensuring proper synchronization
4. Handling architecture-specific requirements

Sources: [source/Backend/KernelMode/ExecMemory/code-patch-tool-darwin.cc]()

#### Cache Management

After modifying executable code, the instruction cache must be invalidated to ensure the processor fetches the updated instructions. The cache management functionality is implemented in the `clear-cache-tool-all.c` file, which provides a common interface for all supported platforms.

```c
void ClearCache(void *start, void *end) {
  return;
}
```

It's important to note that the implementation shown above is a simplified placeholder. The actual implementation likely contains platform-specific code to properly flush the instruction cache after code modifications.

Sources: [source/Backend/KernelMode/ExecMemory/clear-cache-tool-all.c:1-3]()

### Platform Utilities

The platform utilities provide support for working with kernel processes and memory on Darwin-based systems.

#### Process Runtime Utility

The `ProcessRuntimeUtility.cc` file implements functionality for interacting with processes at runtime in kernel mode. This includes:

1. Retrieving process information
2. Identifying memory regions
3. Managing process-specific resources
4. Handling process lifecycle events

Sources: [source/Backend/KernelMode/PlatformUtil/Darwin/ProcessRuntimeUtility.cc]()

### Unified Platform Interface

The `platform-darwin.cc` file provides a unified interface for platform-specific operations, abstracting away the details of the Darwin kernel environment. This allows the rest of the Dobby framework to work with kernel code patching without needing to handle platform-specific details directly.

Sources: [source/Backend/KernelMode/UnifiedInterface/platform-darwin.cc]()

## Workflow of Kernel Mode Code Patching

The following diagram illustrates the typical workflow for patching code in kernel mode:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant API as "Dobby API"
    participant KPatch as "Kernel Patch Manager"
    participant MemMgr as "Memory Protection Manager"
    participant Writer as "Memory Writer"
    participant Cache as "Cache Invalidator"
    
    Client->>API: Call DobbyCodePatch with kernel address
    API->>KPatch: Forward request to kernel mode subsystem
    KPatch->>MemMgr: Request temporary memory permission change
    MemMgr-->>KPatch: Confirm memory now writable
    KPatch->>Writer: Perform actual memory write
    Writer-->>KPatch: Confirm write completed
    KPatch->>MemMgr: Restore original memory permissions
    MemMgr-->>KPatch: Confirm permissions restored
    KPatch->>Cache: Request cache invalidation
    Cache-->>KPatch: Confirm cache invalidated
    KPatch-->>API: Return success status
    API-->>Client: Return result
```

Sources: [source/Backend/KernelMode/ExecMemory/code-patch-tool-darwin.cc](), [source/Backend/KernelMode/ExecMemory/clear-cache-tool-all.c]()

## Comparison with User Mode Patching

Kernel mode code patching differs from user mode patching in several important ways:

| Aspect | User Mode Patching | Kernel Mode Patching |
|--------|-------------------|----------------------|
| Memory Protection | Standard user-level protection | Elevated kernel-level protection |
| Permissions Required | Regular process permissions | Elevated/root permissions |
| Failure Impact | Application crash | Potential system crash |
| Implementation Complexity | Lower | Higher |
| Cross-Platform Support | Extensive | Limited (mainly Darwin) |
| Security Implications | Limited to process | System-wide implications |

Sources: [source/Backend/KernelMode/ExecMemory/code-patch-tool-darwin.cc](), [source/Backend/KernelMode/UnifiedInterface/platform-darwin.cc]()

## Security Considerations

Kernel mode code patching involves modifying memory in the kernel space, which carries significant security and stability risks:

1. **System Stability**: Incorrect patches can lead to system crashes or kernel panics
2. **Security Vulnerabilities**: Improper implementation could potentially introduce security vulnerabilities
3. **Platform Restrictions**: Modern operating systems implement various protections against kernel memory modification
4. **Privilege Requirements**: Elevated privileges are typically required to modify kernel memory

The Dobby implementation aims to mitigate these risks through careful memory management and platform-specific safeguards.

## Usage Guidelines

When using Dobby's kernel mode code patching functionality:

1. Ensure your application has the necessary privileges to modify kernel memory
2. Test thoroughly in a controlled environment before deployment
3. Implement proper error handling to recover from failed patching attempts
4. Be aware of platform-specific restrictions and limitations
5. Consider whether user mode alternatives might be sufficient for your use case

## Current Limitations

The kernel mode code patching implementation in Dobby currently has some limitations:

1. Primary focus on Darwin-based systems (macOS/iOS)
2. Limited documentation on the internal implementation details
3. Simplified cache invalidation mechanism
4. Potential compatibility issues with newer OS security features

## Platform Support Status

| Platform | Support Status | Implementation Files |
|----------|---------------|---------------------|
| Darwin (macOS/iOS) | Implemented | `code-patch-tool-darwin.cc`, `ProcessRuntimeUtility.cc`, `platform-darwin.cc` |
| Linux | Limited/Unknown | Not visible in provided files |
| Android | Limited/Unknown | Not visible in provided files |
| Windows | Limited/Unknown | Not visible in provided files |

Sources: [source/Backend/KernelMode/ExecMemory/code-patch-tool-darwin.cc](), [source/Backend/KernelMode/PlatformUtil/Darwin/ProcessRuntimeUtility.cc](), [source/Backend/KernelMode/UnifiedInterface/platform-darwin.cc]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [builtin-plugin/ImportTableReplace/dobby_import_replace.cc](builtin-plugin/ImportTableReplace/dobby_import_replace.cc)
- [builtin-plugin/ObjcRuntimeReplace/dobby_objc_message_hook.h](builtin-plugin/ObjcRuntimeReplace/dobby_objc_message_hook.h)
- [builtin-plugin/SupervisorCallMonitor/CMakeLists.txt](builtin-plugin/SupervisorCallMonitor/CMakeLists.txt)
- [builtin-plugin/SupervisorCallMonitor/mach_system_call_log_handler.cc](builtin-plugin/SupervisorCallMonitor/mach_system_call_log_handler.cc)
- [builtin-plugin/SupervisorCallMonitor/sensitive_api_monitor.cc](builtin-plugin/SupervisorCallMonitor/sensitive_api_monitor.cc)
- [builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.cc](builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.cc)
- [builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.h](builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.h)
- [builtin-plugin/SupervisorCallMonitor/system_call_log_handler.cc](builtin-plugin/SupervisorCallMonitor/system_call_log_handler.cc)
- [builtin-plugin/SymbolResolver/CMakeLists.txt](builtin-plugin/SymbolResolver/CMakeLists.txt)
- [builtin-plugin/SymbolResolver/macho/macho_ctx.cc](builtin-plugin/SymbolResolver/macho/macho_ctx.cc)
- [builtin-plugin/SymbolResolver/macho/macho_ctx.h](builtin-plugin/SymbolResolver/macho/macho_ctx.h)
- [builtin-plugin/SymbolResolver/pe/dobby_symbol_resolver.cc](builtin-plugin/SymbolResolver/pe/dobby_symbol_resolver.cc)
- [cmake/dobby.xcode.source.cmake](cmake/dobby.xcode.source.cmake)
- [tests/test_native.cpp](tests/test_native.cpp)

</details>



The Plugin System in Dobby provides a modular architecture that extends the core hooking functionality through specialized plugins. This system allows Dobby to separate concerns between its core interception mechanisms and additional capabilities such as symbol resolution, monitoring, and runtime manipulation.

This page documents the plugin architecture, built-in plugins, and how they integrate with the core framework. For information about the core architecture, see [Core Architecture](#2).

## Plugin Architecture

The Dobby Plugin System follows a registration-based architecture where plugins register handlers or replace functionality through well-defined interfaces. Plugins typically integrate directly with Dobby's core hooking engine while maintaining a clean separation of concerns.

```mermaid
graph TD
    A["Dobby Core"] --> B["Plugin System"]
    
    B --> C["Symbol Resolver Plugin"]
    B --> D["Import Table Replace Plugin"]
    B --> E["SupervisorCall Monitor"]
    B --> F["ObjcRuntime Replace"]
    
    C --> G["Platform-specific Symbol Resolution"]
    C --> G1["Mach-O Symbols"]
    C --> G2["ELF Symbols"]
    C --> G3["PE Symbols"]
    
    D --> H["Import Table Modification"]
    E --> I["System/Mach Call Monitoring"]
    F --> J["Objective-C Method Swizzling"]
    
    A --> K["InterceptRouting"]
    A --> L["TrampolineBridge"]
    A --> M["InstructionRelocation"]
```

Sources: [builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.cc:8-40](), [builtin-plugin/SymbolResolver/CMakeLists.txt:1-53]()

## Built-in Plugins

Dobby includes several built-in plugins that extend its core functionality:

### Symbol Resolver Plugin

The Symbol Resolver plugin provides platform-specific symbol resolution across different executable formats:

- Mach-O resolver for Darwin platforms (macOS/iOS)
- ELF resolver for Linux/Android
- PE resolver for Windows

This plugin enables Dobby to locate function addresses by symbol name, which is crucial for hooking based on function names rather than addresses.

```mermaid
graph TB
    A["DobbySymbolResolver()"] --> B{"Platform Check"}
    B -->|"Darwin"| C["Mach-O Symbol Resolution"]
    B -->|"Linux/Android"| D["ELF Symbol Resolution"]
    B -->|"Windows"| E["PE Symbol Resolution"]
    
    C --> F["macho_ctx_t"]
    C --> G["symbol_resolve_options()"]
    
    D --> H["dlsym() + ELF Internal"]
    
    E --> I["LoadLibraryEx + GetProcAddress"]
    
    F --> J["iterate_symbol_table()"]
    F --> K["iterate_exported_symbol()"]
```

Sources: [builtin-plugin/SymbolResolver/macho/macho_ctx.cc:385-419](), [builtin-plugin/SymbolResolver/pe/dobby_symbol_resolver.cc:16-26]()

The Symbol Resolver plugin follows a platform-based architecture where symbol resolution strategies are implemented for each supported executable format. The main entry point is `DobbySymbolResolver()`, which branches to the appropriate platform-specific implementation.

### Import Table Replace Plugin

This plugin enables the modification of import tables in binary executables, allowing for the redirection of imported functions to custom implementations.

```mermaid
sequenceDiagram
    participant App as Application
    participant Dobby as DobbyImportTableReplace
    participant ImageFinder as Process Module Enumeration
    participant GOT as GOT Resolution
    
    App->>Dobby: DobbyImportTableReplace(image, symbol, fake_func, orig_func_ptr)
    Dobby->>ImageFinder: Find matching module
    ImageFinder-->>Dobby: Return module info
    Dobby->>GOT: get_global_offset_table_stub()
    GOT-->>Dobby: Return GOT stub location
    Dobby->>Dobby: Save original function pointer
    Dobby->>Dobby: Replace with fake function
    Dobby-->>App: Return success
```

Sources: [builtin-plugin/ImportTableReplace/dobby_import_replace.cc:146-192]()

The Import Table Replace plugin allows for hooking at the dynamic linking level, which can be more efficient than instruction patching in some cases. It specifically targets the Global Offset Table (GOT) on platforms like iOS/macOS to redirect function calls.

### SupervisorCall Monitor

The SupervisorCall Monitor plugin provides mechanisms to monitor and intercept system calls and Mach calls on Darwin systems. It registers handlers that are triggered when specific system calls occur.

```mermaid
graph TD
    A["supervisor_call_monitor_init()"] --> B["Setup"]
    B --> C["Create Logger"]
    B --> D["Enable Near Trampoline"]
    
    E["supervisor_call_monitor_register_handler()"] --> F["Register Callback"]
    F --> G["Add to g_supervisor_call_handlers"]
    
    H["supervisor_call_monitor_register_svc()"] --> I["Register SVC Address"]
    I --> J["DobbyInstrument()"]
    
    K["syscall_log_handler()/mach_syscall_log_handler()"] --> L["Process SVC"]
    L --> M["Log Call Information"]
```

Sources: [builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.cc:95-139](), [builtin-plugin/SupervisorCallMonitor/system_call_log_handler.cc:76-98]()

The SupervisorCall Monitor plugin includes specific handlers for different types of supervisor calls:

1. **System Call Monitor**: Logs standard system calls
2. **Mach System Call Monitor**: Logs Mach-specific system calls
3. **Sensitive API Monitor**: Monitors and potentially modifies sensitive API calls (e.g., ptrace)

### ObjcRuntime Replace

This plugin provides functionality to hook Objective-C methods by intercepting the message dispatch system. It's particularly useful for iOS/macOS applications.

```mermaid
graph TD
    A["DobbyHookMessageEx()"] --> B["Resolve Method Implementation"]
    B --> C["Hook Method"]
    
    D["install_objc_hook_name Macro"] --> E["Generate Hooking Code"]
    E --> F["Define fake_METHOD"]
    E --> G["Store orig_METHOD"]
    E --> H["Register Hook"]
```

Sources: [builtin-plugin/ObjcRuntimeReplace/dobby_objc_message_hook.h:10-14]()

The ObjcRuntime Replace plugin provides a simplified interface for hooking Objective-C methods through the `DobbyHookMessageEx()` function and the `install_objc_hook_name` macro.

## Plugin Registration

Plugins in Dobby follow a handler registration pattern, where plugins register callbacks that are triggered when specific events occur. This is exemplified by the SupervisorCall Monitor plugin:

```mermaid
sequenceDiagram
    participant App as Application
    participant Monitor as SupervisorCallMonitor
    participant Dobby as Dobby Core
    participant Handlers as Handler Vector
    
    App->>Monitor: supervisor_call_monitor_register_handler(handler)
    Monitor->>Handlers: Push handler to g_supervisor_call_handlers
    
    App->>Monitor: supervisor_call_monitor_register_svc(addr)
    Monitor->>Dobby: DobbyInstrument(addr, common_handler)
    
    Dobby->>Monitor: common_supervisor_call_monitor_handler()
    Monitor->>Handlers: Iterate handlers
    Handlers->>Handlers: Call each handler
```

Sources: [builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.cc:8-40](), [builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.h:10-24]()

The registration process typically involves:

1. Initializing the plugin system
2. Registering specific handlers or replacements
3. Setting up the necessary hooks via Dobby's core API (`DobbyHook`, `DobbyInstrument`, etc.)

## Plugin Integration Example

The following table illustrates how the different plugins integrate with Dobby's core:

| Plugin | Integration Method | Core API Used | Example Usage |
|--------|-------------------|--------------|--------------|
| Symbol Resolver | Public API: `DobbySymbolResolver` | N/A (Used by core) | `void *addr = DobbySymbolResolver("libsystem.dylib", "open");` |
| Import Table Replace | Public API: `DobbyImportTableReplace` | Memory modification | `DobbyImportTableReplace("libtest.dylib", "open", fake_open, &orig_open);` |
| SupervisorCall Monitor | Registration: `supervisor_call_monitor_register_handler` | `DobbyInstrument` | `supervisor_call_monitor_register_syscall_call_log_handler();` |
| ObjcRuntime Replace | Public API: `DobbyHookMessageEx` | `DobbyHook` | `DobbyHookMessageEx("NSString", "stringWithUTF8String:", fake_impl, &orig_impl);` |

Sources: [tests/test_native.cpp:10-73](), [builtin-plugin/SupervisorCallMonitor/system_call_log_handler.cc:95-98]()

## Plugin File Structure

The built-in plugins in Dobby are organized in the `builtin-plugin` directory with each plugin having its own subdirectory:

```mermaid
graph TD
    A["builtin-plugin/"] --> B["SymbolResolver/"]
    A --> C["ImportTableReplace/"]
    A --> D["SupervisorCallMonitor/"]
    A --> E["ObjcRuntimeReplace/"]
    
    B --> B1["macho/"]
    B --> B2["elf/"]
    B --> B3["pe/"]
    
    D --> D1["supervisor_call_monitor.cc"]
    D --> D2["system_call_log_handler.cc"]
    D --> D3["mach_system_call_log_handler.cc"]
    D --> D4["sensitive_api_monitor.cc"]
```

Sources: [builtin-plugin/SymbolResolver/CMakeLists.txt:11-46](), [builtin-plugin/SupervisorCallMonitor/CMakeLists.txt:1-24]()

Each plugin's CMakeLists.txt file defines the compilation units and dependencies required for that specific plugin. Plugins can be conditionally included based on the target platform and build configuration.

## Conclusion

The Plugin System in Dobby provides a modular approach to extending the core hooking functionality. The built-in plugins cover essential capabilities like symbol resolution, import table manipulation, system call monitoring, and Objective-C method swizzling. The registration-based architecture allows for a clean separation of concerns between the core hooking engine and extended functionality.

For developers looking to extend Dobby, the existing plugins provide patterns that can be followed to implement custom functionality while maintaining integration with the core framework.

---

# Page: Symbol Resolver Plugin

# Symbol Resolver Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [builtin-plugin/SymbolResolver/CMakeLists.txt](builtin-plugin/SymbolResolver/CMakeLists.txt)
- [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc](builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc)
- [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc](builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc)
- [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver_priv.h](builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver_priv.h)
- [builtin-plugin/SymbolResolver/macho/macho_ctx.cc](builtin-plugin/SymbolResolver/macho/macho_ctx.cc)
- [builtin-plugin/SymbolResolver/macho/macho_ctx.h](builtin-plugin/SymbolResolver/macho/macho_ctx.h)
- [builtin-plugin/SymbolResolver/macho/shared-cache/dyld_cache_format.h](builtin-plugin/SymbolResolver/macho/shared-cache/dyld_cache_format.h)
- [tests/test_native.cpp](tests/test_native.cpp)

</details>



## Purpose and Overview

The Symbol Resolver Plugin is a core component of the Dobby framework that provides symbolic address resolution for different executable formats across various platforms. It translates symbol names (function names, variable names) into their corresponding memory addresses, enabling Dobby to locate and hook functions by their symbolic names rather than requiring raw addresses.

For information about using the resolved symbols for function hooking, see [Function Hooking](#3).

Sources: [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc](), [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc]()

## Architecture

The Symbol Resolver Plugin uses a unified interface with platform-specific implementations to handle the different executable formats used by supported operating systems.

### Component Architecture Diagram

```mermaid
graph TD
    A["DobbySymbolResolver API"] --> B{"Platform Type"}
    B -->|"macOS/iOS"| C["Mach-O Symbol Resolver"]
    B -->|"Linux/Android"| D["ELF Symbol Resolver"]
    B -->|"Windows"| E["PE Symbol Resolver"]
    
    C --> F["Shared Cache Resolution"]
    C --> G["Regular Mach-O Resolution"]
    
    D --> H["dlsym Resolution"]
    D --> I["Internal ELF Resolution"]
    
    C --> J["Symbol Table Lookup"]
    C --> K["Export Table Lookup"]
    G --> J
    G --> K
    
    F --> L["Shared Cache Symbol Table"]
    
    I --> M["ELF Symbol Table"]
    I --> N["ELF Dynamic Symbol Table"]
```

Sources: [builtin-plugin/SymbolResolver/CMakeLists.txt:11-46](), [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc:23-114](), [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:218-238]()

### Resolution Flow Diagram

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Resolver as "DobbySymbolResolver"
    participant Platform as "Platform Resolver"
    participant ModuleMap as "Process Module Map"
    participant SymTable as "Symbol Tables"
    
    Client->>Resolver: DobbySymbolResolver(image_name, symbol_name)
    Resolver->>ModuleMap: Get list of loaded modules
    ModuleMap-->>Resolver: Return module list
    
    alt macOS/iOS
        Resolver->>Platform: Check if symbol in shared cache
        Platform->>SymTable: Query shared cache symbols
        SymTable-->>Platform: Return address if found
        Platform->>Platform: Apply runtime slide if needed
        Platform-->>Resolver: Return symbol address
        
        opt Symbol not found in shared cache
            Resolver->>Platform: Try regular Mach-O resolution
            Platform->>SymTable: Iterate symbol/export tables
            SymTable-->>Platform: Return address if found
            Platform-->>Resolver: Return symbol address
        end
    else Linux/Android
        Resolver->>Platform: Try dlsym first
        Platform-->>Resolver: Return address if found
        
        opt Symbol not found via dlsym
            Resolver->>Platform: Use internal ELF resolution
            Platform->>ModuleMap: Iterate through loaded modules
            loop For each module
                Platform->>SymTable: Check symbol tables
                SymTable-->>Platform: Return address if found
            end
            Platform-->>Resolver: Return symbol address
        end
    end
    
    Resolver-->>Client: Return resolved address
```

Sources: [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc:23-114](), [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:218-238]()

## Implementation Details

### Common Interface

The Symbol Resolver plugin exposes a common interface function regardless of platform:

```c
void *DobbySymbolResolver(const char *image_name, const char *symbol_name_pattern);
```

Parameters:
- `image_name`: Name or path of the binary/library containing the symbol (can be NULL to search all loaded modules)
- `symbol_name_pattern`: Name of the symbol to resolve

Return value:
- Memory address of the resolved symbol, or NULL if not found

Sources: [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc:23](), [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:218]()

### Platform-Specific Implementations

#### macOS/iOS (Mach-O)

The Mach-O symbol resolver handles both regular Mach-O binaries and symbols in the dyld shared cache.

The resolution process follows these steps:

1. Iterate through all loaded modules using `ProcessRuntime::getModuleMap()`
2. Filter modules based on the specified `image_name`
3. For each matching module:
   - Check if it's in the shared cache (for ARM/ARM64)
   - If in shared cache, use `shared_cache_get_symbol_table` to get the symbol table
   - Otherwise, create a `macho_ctx_t` and use its `symbol_resolve` method
4. Special handling for dyld symbols if specifically requested

Sources: [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc:23-114](), [builtin-plugin/SymbolResolver/macho/macho_ctx.cc:385-419]()

#### Symbol Resolution in Mach-O

The `macho_ctx_t` class provides two main symbol resolution methods:

1. Symbol table lookup (`iterate_symbol_table`):
   - Iterates through the `nlist_t` entries in the symbol table
   - Compares symbol names and returns matching address

2. Export table lookup (`iterate_exported_symbol`):
   - Uses trie-walking algorithm to find exported symbols
   - Handles regular exports, thread-local symbols, and absolute addresses

Sources: [builtin-plugin/SymbolResolver/macho/macho_ctx.cc:178-201](), [builtin-plugin/SymbolResolver/macho/macho_ctx.cc:334-383]()

#### Linux/Android (ELF)

The ELF symbol resolver uses a two-step approach:

1. Try to resolve the symbol using `dlsym(RTLD_DEFAULT, symbol_name_pattern)`
2. If not found, fall back to internal ELF parsing with `resolve_elf_internal_symbol()`

The internal ELF resolution:
- Maps the module file using `MmapFileManager`
- Initializes an `elf_ctx_t` structure to parse the ELF headers
- Iterates through both the regular symbol table and dynamic symbol table
- Adjusts the address based on the module's load address

Sources: [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:218-238](), [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:138-165](), [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:167-213]()

## ELF Context Structure

The ELF context (`elf_ctx_t`) structure contains parsed information from an ELF file:

| Field              | Description                                      |
|--------------------|--------------------------------------------------|
| `header`           | Pointer to the ELF header                        |
| `load_bias`        | Load bias for address calculations               |
| `sym_sh_`          | Pointer to symbol section header                 |
| `dynsym_sh_`       | Pointer to dynamic symbol section header         |
| `strtab_`          | String table for regular symbols                 |
| `symtab_`          | Regular symbol table                             |
| `dynstrtab_`       | String table for dynamic symbols                 |
| `dynsymtab_`       | Dynamic symbol table                             |
| Various hash fields | For GNU hash table lookup                        |

Sources: [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:18-43]()

## Mach-O Context Structure

The Mach-O context (`macho_ctx_t`) structure manages parsed Mach-O binary information:

| Field                | Description                                      |
|----------------------|--------------------------------------------------|
| `header`             | Pointer to the Mach-O header                     |
| `cache_header`       | Pointer to shared cache header (if applicable)   |
| `load_vmaddr`        | Base load address                                |
| `vmsize`             | Size of virtual memory region                    |
| `slide`              | ASLR slide value                                 |
| `linkedit_base`      | Base address of LINKEDIT segment                 |
| Segment pointers     | Pointers to various segments (TEXT, DATA, etc.)  |
| Command pointers     | Pointers to load commands (symtab, dyld_info)    |
| `symtab`, `strtab`   | Symbol table and string table pointers           |

Sources: [builtin-plugin/SymbolResolver/macho/macho_ctx.h:31-87]()

## Special Handling for Shared Cache

On macOS/iOS, many system libraries are stored in a compressed and optimized format called the dyld shared cache. The Symbol Resolver Plugin includes special handling for resolving symbols within the shared cache:

1. Initializes the shared cache context on first use
2. Checks if a module is contained within the shared cache
3. Fetches the symbol table specifically from the shared cache
4. Applies the runtime slide to addresses from the shared cache

Sources: [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc:51-73](), [builtin-plugin/SymbolResolver/macho/shared-cache/dyld_cache_format.h]()

## Integration with Dobby Framework

The Symbol Resolver Plugin is integrated with other Dobby components in several ways:

### Usage with Hook Installation

```mermaid
graph LR
    A["Client Code"] --> B["DobbySymbolResolver"]
    B --> C["Symbol Address"]
    C --> D["DobbyHook"]
    A --> E["Function name"]
    E --> B
    D --> F["Installed Hook"]
```

The common pattern for using the Symbol Resolver to install hooks:

1. Call `DobbySymbolResolver` with the library name and symbol name
2. Use the returned address as input to `DobbyHook` or `DobbyInstrument`

Example:
```c
void *sym_addr = DobbySymbolResolver("libsystem.dylib", "open");
DobbyHook(sym_addr, my_open_replacement, &original_open);
```

Sources: [tests/test_native.cpp:43-46](), [tests/test_native.cpp:60-66]()

## Build Configuration

The Symbol Resolver plugin is built with platform-specific source files based on the target platform:

- For Darwin (macOS/iOS): Includes Mach-O and shared cache handling
- For Linux/Android: Includes ELF handling
- For Windows: Includes PE handling

The build is configured in CMakeLists.txt with conditional compilation for each platform.

Sources: [builtin-plugin/SymbolResolver/CMakeLists.txt:11-46]()

## Performance Considerations

The Symbol Resolver uses different optimization strategies for each platform:

1. On macOS/iOS:
   - Caches shared cache information after first initialization
   - Optimizes symbol lookup using data structures like tries for exports

2. On Linux/Android:
   - Uses fast `dlsym` as first attempt before falling back to more expensive parsing
   - Maps module files only when needed

The resolver caches module information to avoid repeatedly parsing the same modules.

Sources: [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc:52-59](), [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:232-234]()

---

# Page: Application Event Monitor

# Application Event Monitor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builtin-plugin/ApplicationEventMonitor/MGCopyAnswerMonitor.cc](builtin-plugin/ApplicationEventMonitor/MGCopyAnswerMonitor.cc)
- [builtin-plugin/ApplicationEventMonitor/dynamic_loader_monitor.cc](builtin-plugin/ApplicationEventMonitor/dynamic_loader_monitor.cc)
- [builtin-plugin/ApplicationEventMonitor/memory_operation_instrument.cc](builtin-plugin/ApplicationEventMonitor/memory_operation_instrument.cc)
- [builtin-plugin/ApplicationEventMonitor/posix_file_descriptor_operation_monitor.cc](builtin-plugin/ApplicationEventMonitor/posix_file_descriptor_operation_monitor.cc)

</details>



## Purpose and Scope

The Application Event Monitor is a plugin within the Dobby framework that provides comprehensive runtime monitoring of critical application events. It focuses on intercepting and logging various system and library calls to give developers visibility into an application's behavior without modifying its source code. This plugin is particularly useful for debugging, security analysis, and understanding application behavior.

The Application Event Monitor specifically addresses monitoring of:
- Dynamic library loading operations
- File descriptor operations
- Memory allocations
- Platform-specific system queries

For information about system call monitoring, see [Supervisor Call Monitor](#8.3).

## Architecture Overview

The Application Event Monitor works by utilizing Dobby's core hooking capabilities to intercept key system functions. It employs a non-intrusive approach that allows developers to trace function calls without disrupting the normal execution flow of the application.

```mermaid
graph TD
    A["Application Event Monitor"]
    B["Dynamic Loader Monitor"]
    C["POSIX File Descriptor Monitor"]
    D["Platform-Specific Monitors"]
    E["Memory Operation Monitor"]
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> B1["dlopen() Hooks"]
    B --> B2["dlsym() Hooks"]
    B --> B3["dlclose() Hooks"]
    
    C --> C1["open() Hooks"]
    C --> C2["read() Hooks"]
    C --> C3["write() Hooks"]
    C --> C4["close() Hooks"]
    
    D --> D1["MGCopyAnswer() Hook"]
    
    E --> E1["malloc() Hook"]
    E --> E2["free() Hook"]
    
    style A stroke-width:2px
```

Sources: [builtin-plugin/ApplicationEventMonitor/dynamic_loader_monitor.cc](), [builtin-plugin/ApplicationEventMonitor/posix_file_descriptor_operation_monitor.cc](), [builtin-plugin/ApplicationEventMonitor/MGCopyAnswerMonitor.cc](), [builtin-plugin/ApplicationEventMonitor/memory_operation_instrument.cc]()

## Monitoring Process Flow

Each monitoring component follows a similar pattern, intercepting function calls, logging relevant information, and then allowing the original function to execute.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Hook as "Dobby Hook"
    participant Monitor as "Event Monitor"
    participant OrigFunc as "Original Function"
    
    App->>Hook: Call system function
    Hook->>Monitor: Intercept call
    Monitor->>Monitor: Log call details
    Monitor->>OrigFunc: Call original function
    OrigFunc->>Monitor: Return result
    Monitor->>App: Return result to application
```

Sources: [builtin-plugin/ApplicationEventMonitor/dynamic_loader_monitor.cc](), [builtin-plugin/ApplicationEventMonitor/posix_file_descriptor_operation_monitor.cc]()

## Dynamic Loader Monitor

The Dynamic Loader Monitor tracks the loading, symbol resolution, and unloading of dynamic libraries at runtime. It maintains an internal map of loaded libraries which allows for comprehensive tracking of library usage throughout an application's lifecycle.

### Implementation Details

The monitor hooks three key functions of the dynamic linker:

1. **dlopen/\_\_loader_dlopen** - Tracks when libraries are loaded
2. **dlsym** - Monitors symbol resolution from loaded libraries
3. **dlclose** - Tracks when libraries are unloaded

```mermaid
graph TD
    A["Dynamic Loader Monitor"]
    B["traced_dlopen_handle_list<br>(Library Tracking Map)"]
    
    C["fake_dlopen()"]
    D["fake_dlsym()"]
    E["fake_dlclose()"]
    
    F["orig_dlopen()"]
    G["orig_dlsym()"]
    H["orig_dlclose()"]
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    C -->|"calls"| F
    C -->|"updates"| B
    
    D -->|"looks up in"| B
    D -->|"calls"| G
    
    E -->|"removes from"| B
    E -->|"calls"| H
```

The monitor maintains a hash map (`traced_dlopen_handle_list`) that associates library handles with their file paths. When a library is loaded via `dlopen`, the monitor records the handle and file path. When `dlsym` is called, it looks up the handle in the map to log which library is being queried. When `dlclose` is called, it removes the handle from the map.

Sources: [builtin-plugin/ApplicationEventMonitor/dynamic_loader_monitor.cc:20-76]()

## POSIX File Descriptor Operation Monitor

The POSIX File Descriptor Operation Monitor tracks file operations by intercepting system calls for opening, reading, writing, and closing files.

### Implementation Details

This monitor hooks four primary file operations:

1. **open/\_\_open** - Tracks file opening operations
2. **read** - Monitors data read from files 
3. **write** - Tracks data written to files
4. **close** - Monitors file closing operations

```mermaid
graph TD
    A["POSIX File Monitor"]
    B["posix_file_descriptors<br>(File Descriptor Map)"]
    
    C["fake_open()"]
    D["fake_read()"]
    E["fake_write()"]
    F["fake_close()"]
    
    G["orig_open()"]
    H["orig_read()"]
    I["orig_write()"]
    J["orig_close()"]
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    
    C -->|"calls"| G
    C -->|"stores mapping"| B
    
    D -->|"looks up in"| B
    D -->|"calls"| H
    
    E -->|"looks up in"| B
    E -->|"calls"| I
    
    F -->|"removes from"| B
    F -->|"calls"| J
```

Similarly to the Dynamic Loader Monitor, this component uses a hash map (`posix_file_descriptors`) to associate file descriptors with their paths. This allows the monitor to log meaningful file paths rather than just numeric file descriptors when read, write, or close operations occur.

Sources: [builtin-plugin/ApplicationEventMonitor/posix_file_descriptor_operation_monitor.cc:24-108]()

## Platform-Specific Monitors

### MGCopyAnswer Monitor (Apple Platforms)

The MGCopyAnswer Monitor is specific to Apple platforms and intercepts calls to the MGCopyAnswer function, which is used to retrieve system information.

```mermaid
graph TD
    A["MGCopyAnswer Monitor"]
    B["common_handler()"]
    C["MGCopyAnswer() Original Function"]
    
    A -->|"instruments"| B
    B -->|"extracts key parameter"| D["CFStringRef conversion"]
    D -->|"logs"| E["System Property Query"]
    B -->|"continues execution to"| C
```

This monitor extracts the `CFStringRef` key parameter from the function call, converts it to a C string, and logs the system property being queried.

Sources: [builtin-plugin/ApplicationEventMonitor/MGCopyAnswerMonitor.cc:6-33]()

## Memory Operation Monitoring

The Memory Operation Instrument monitors memory allocation and deallocation operations by intercepting calls to `malloc` and `free`.

### Implementation Details

The monitor hooks:

1. **malloc** - Tracks memory allocation requests
2. **free** - Monitors memory freeing operations

```mermaid
graph TD
    A["Memory Operation Monitor"]
    
    B["malloc_handler()"]
    C["free_handler()"]
    
    D["malloc() Original Function"]
    E["free() Original Function"]
    
    A -->|"instruments"| B
    A -->|"instruments"| C
    
    B -->|"extracts size parameter"| F["Format and Log Size"]
    B -->|"continues execution to"| D
    
    C -->|"extracts pointer parameter"| G["Format and Log Address"]
    C -->|"continues execution to"| E
```

This monitor uses a custom formatting approach to avoid using `printf` (which would cause recursive calls to `malloc`), thereby preventing infinite loops when monitoring memory functions.

Sources: [builtin-plugin/ApplicationEventMonitor/memory_operation_instrument.cc:7-52]()

## Register Context Handling

All monitors in the Application Event Monitor system share a common method for extracting function arguments from register contexts, which makes the implementation cross-architecture compatible.

```mermaid
graph TD
    A["getCallFirstArg() Function"]
    B["DobbyRegisterContext"]
    
    A -->|"inspects"| B
    
    B -->|"x86_64 Windows"| C["rcx register"]
    B -->|"x86_64 Unix"| D["rdi register"]
    B -->|"ARM64"| E["x0 register"]
    B -->|"ARM32"| F["r0 register"]
    
    C --> G["Return First Argument"]
    D --> G
    E --> G
    F --> G
```

This function abstracts away the architecture-specific details of accessing function parameters, making the monitors more portable across different CPU architectures.

Sources: [builtin-plugin/ApplicationEventMonitor/MGCopyAnswerMonitor.cc:8-24](), [builtin-plugin/ApplicationEventMonitor/memory_operation_instrument.cc:7-23]()

## Usage

The Application Event Monitor components are designed to be easily enabled or disabled via the constructor attribute. Each monitoring component can be individually activated by uncommenting the initialization code in each file's constructor.

For example, to enable dynamic loader monitoring:

```c
__attribute__((constructor)) static void ctor() {
#if defined(__ANDROID__)
  DobbyHook((void *)DobbySymbolResolver(NULL, "__loader_dlopen"), (void *)fake_loader_dlopen,
            (void **)&orig_loader_dlopen);
#else
  DobbyHook((void *)DobbySymbolResolver(NULL, "dlopen"), (void *)fake_dlopen, (void **)&orig_dlopen);
#endif

  DobbyHook((void *)dlsym, (void *)fake_dlsym, (void **)&orig_dlsym);
  DobbyHook((void *)dlclose, (void *)fake_dlclose, (void **)&orig_dlclose);
}
```

Sources: [builtin-plugin/ApplicationEventMonitor/dynamic_loader_monitor.cc:78-94](), [builtin-plugin/ApplicationEventMonitor/posix_file_descriptor_operation_monitor.cc:110-120](), [builtin-plugin/ApplicationEventMonitor/MGCopyAnswerMonitor.cc:35-46]()

## Integration with Dobby Core

The Application Event Monitor relies on Dobby's core hooking capabilities, particularly the `DobbyHook` and `DobbyInstrument` functions. `DobbyHook` replaces the original function with a custom implementation, while `DobbyInstrument` allows monitoring without replacing the function.

| Monitor Type | Primary Hooking Method | Functions Hooked |
|--------------|------------------------|------------------|
| Dynamic Loader | DobbyHook | dlopen, dlsym, dlclose |
| File Operations | DobbyHook | open, read, write, close |
| MGCopyAnswer | DobbyInstrument | MGCopyAnswer |
| Memory Operations | DobbyInstrument | malloc, free |

The plugin architecture allows these monitors to be compiled into Dobby as needed, providing a flexible approach to application monitoring.

Sources: [builtin-plugin/ApplicationEventMonitor/dynamic_loader_monitor.cc:86-92](), [builtin-plugin/ApplicationEventMonitor/posix_file_descriptor_operation_monitor.cc:112-118](), [builtin-plugin/ApplicationEventMonitor/MGCopyAnswerMonitor.cc:43]()

---

# Page: Supervisor Call Monitor

# Supervisor Call Monitor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builtin-plugin/ImportTableReplace/dobby_import_replace.cc](builtin-plugin/ImportTableReplace/dobby_import_replace.cc)
- [builtin-plugin/ObjcRuntimeReplace/dobby_objc_message_hook.h](builtin-plugin/ObjcRuntimeReplace/dobby_objc_message_hook.h)
- [builtin-plugin/SupervisorCallMonitor/CMakeLists.txt](builtin-plugin/SupervisorCallMonitor/CMakeLists.txt)
- [builtin-plugin/SupervisorCallMonitor/mach_system_call_log_handler.cc](builtin-plugin/SupervisorCallMonitor/mach_system_call_log_handler.cc)
- [builtin-plugin/SupervisorCallMonitor/sensitive_api_monitor.cc](builtin-plugin/SupervisorCallMonitor/sensitive_api_monitor.cc)
- [builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.cc](builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.cc)
- [builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.h](builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.h)
- [builtin-plugin/SupervisorCallMonitor/system_call_log_handler.cc](builtin-plugin/SupervisorCallMonitor/system_call_log_handler.cc)
- [builtin-plugin/SymbolResolver/pe/dobby_symbol_resolver.cc](builtin-plugin/SymbolResolver/pe/dobby_symbol_resolver.cc)
- [cmake/dobby.xcode.source.cmake](cmake/dobby.xcode.source.cmake)

</details>



## Purpose and Scope

The Supervisor Call Monitor is a plugin for the Dobby framework that provides systematic monitoring and interception of system calls (supervisor calls or SVCs) in iOS and macOS applications. It allows for observing, logging, and potentially modifying the behavior of system calls, providing valuable insights for debugging, security research, and runtime analysis. This module specifically focuses on monitoring low-level system interactions without modifying the original application code.

For information about other monitoring capabilities, see [Application Event Monitor](#8.2) which focuses on general function call monitoring.

## Architecture Overview

The Supervisor Call Monitor is designed with a modular architecture that integrates seamlessly with the Dobby instrumentation framework. The system consists of handler registration, SVC instruction identification, and specialized monitors for different types of system calls.

```mermaid
graph TD
    A["supervisor_call_monitor"]
    B["syscall_log_handler"]
    C["mach_system_call_monitor"]
    D["sensitive_api_monitor"]
    E["Dobby Core"]
    F["App Binary"]
    G["System Libraries"]
    
    A -->|"registers"| B
    A -->|"registers"| C
    A -->|"registers"| D
    
    A -->|"finds SVC instructions"| F
    A -->|"finds SVC instructions"| G
    
    A -->|"uses DobbyInstrument"| E
    E -->|"inserts monitor"| F
    E -->|"inserts monitor"| G
    
    B -->|"logs standard syscalls"| H["Async Logger"]
    C -->|"logs Mach syscalls"| H
    D -->|"monitors sensitive APIs"| H
    
    I["g_supervisor_call_handlers"] -->|"stores"| A
    J["g_svc_addr_array"] -->|"stores"| A
```

Sources: [builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.cc](), [builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.h]()

## Core Components

### Handler Registration System

The Supervisor Call Monitor uses a centralized handler registration system to manage callbacks for system call events. Each registered handler receives the register context and intercept information when a system call occurs.

```mermaid
sequenceDiagram
    participant App as "Client Code"
    participant Monitor as "SupervisorCallMonitor"
    participant Handlers as "g_supervisor_call_handlers"
    participant Dobby as "Dobby Instrumentation"
    participant SVC as "SVC Instruction"
    
    App->>Monitor: "supervisor_call_monitor_register_handler()"
    Monitor->>Handlers: "Add handler to vector"
    App->>Monitor: "supervisor_call_monitor_register_svc()"
    Monitor->>Dobby: "DobbyInstrument(svc_addr, common_handler)"
    
    Note over SVC: "SVC instruction executed"
    SVC->>Dobby: "Trigger instrumentation"
    Dobby->>Monitor: "Call common_supervisor_call_monitor_handler"
    Monitor->>Handlers: "Iterate through handlers"
    loop For each handler
        Handlers->>SVC: "Call handler with context"
    end
```

Sources: [builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.cc:36-41](), [builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.cc:27-34]()

The system maintains two key data structures:
- `g_supervisor_call_handlers`: A vector storing registered handler callbacks
- `g_svc_addr_array`: A vector of memory addresses where SVC instructions have been identified

When a system call is intercepted, the common handler (`common_supervisor_call_monitor_handler`) invokes all registered handlers, providing them with the register context and intercept information.

### SVC Instruction Identification

The monitor scans binary modules to locate SVC (Supervisor Call) instructions for monitoring. On ARM64, these appear as the instruction `0xd4001001`.

```c
// Register an SVC instruction for monitoring
void supervisor_call_monitor_register_svc(addr_t svc_addr) {
  // Check if already registered
  // Add to array and install instrumentation
  DobbyInstrument((void *)svc_addr, common_supervisor_call_monitor_handler);
}

// Scan a binary module for SVC instructions
void supervisor_call_monitor_register_image(void *header) {
  // Find __TEXT,__text section
  // Scan section for SVC instructions (0xd4001001)
  // Register each found SVC
}
```

Sources: [builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.cc:43-61](), [builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.cc:63-74]()

### Initialization and Logging

The monitor initializes an asynchronous logger for recording system call information, which helps prevent performance impact from logging operations.

```c
void supervisor_call_monitor_init() {
  // Create logger file in user's Documents directory
  char logger_path[1024] = {0};
  sprintf(logger_path, "%s%s", getenv("HOME"), "/Documents/svc_monitor.txt");
  async_logger_init(logger_path);
  
  // Enable near trampoline optimization
  dobby_enable_near_trampoline();
}
```

Sources: [builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.cc:130-138]()

## System Call Monitoring

### Standard System Call Monitoring

The standard system call monitor (`system_call_log_handler.cc`) logs information about traditional Unix-style system calls.

```mermaid
graph TD
    A["syscall_log_handler"]
    B["fast_get_caller_from_main_binary"]
    C["getCallFirstArg"]
    D["syscall_num_to_str"]
    E["async_logger_print"]
    
    A -->|"1. Get caller address"| B
    A -->|"2. Check syscall number"| C
    A -->|"3. Translate syscall number"| D
    A -->|"4. Format and log"| E
    
    F["XnuInternal/syscalls.c"] -->|"provides names"| D
```

Sources: [builtin-plugin/SupervisorCallMonitor/system_call_log_handler.cc:76-93](), [builtin-plugin/SupervisorCallMonitor/system_call_log_handler.cc:12-14]()

The system call handler:
1. Identifies the caller address from the main binary
2. Extracts the system call number from register x16 (ARM64) or from the first argument
3. Translates the system call number to a human-readable name
4. Formats and logs the system call information

### Mach System Call Monitoring

For macOS and iOS, the system includes specialized monitoring for Mach system calls, which are the foundation of the macOS/iOS kernel interfaces.

```mermaid
graph TD
    A["mach_syscall_log_handler"]
    B["mach_msg_to_str"]
    C["mach_syscall_num_to_str"]
    D["async_logger_print"]
    
    A -->|"Check syscall number"| E{"Is mach_msg_trap?"}
    E -->|"Yes"| F["Extract mach_msg_header"]
    E -->|"No"| G["Handle other Mach syscalls"]
    
    F -->|"Get message name"| B
    G -->|"Translate syscall number"| C
    
    B -->|"Log message"| D
    C -->|"Log syscall"| D
    
    H["XnuInternal/mach/*.h"] -->|"Message definitions"| B
    I["mach_msg_name_table"] -->|"Hash lookup"| B
```

Sources: [builtin-plugin/SupervisorCallMonitor/mach_system_call_log_handler.cc:167-187](), [builtin-plugin/SupervisorCallMonitor/mach_system_call_log_handler.cc:85-87](), [builtin-plugin/SupervisorCallMonitor/mach_system_call_log_handler.cc:44-83]()

The Mach system call handler:
1. Checks if the syscall is a mach_msg_trap (syscall -31)
2. For mach_msg_trap, extracts the Mach message header and identifies the message type
3. For other Mach syscalls, translates the syscall number to a name
4. Logs the Mach syscall information

The module uses a hash table to efficiently look up Mach message names by their message ID, populated from system header definitions.

## Sensitive API Monitoring

The Supervisor Call Monitor includes special handling for sensitive APIs that are commonly used for security checks, anti-debugging, and application integrity verification.

```mermaid
graph TD
    A["sensitive_api_monitor"]
    B["supervisor_call_monitor_register_sensitive_api_handler"]
    C["sensitive_api_handler"]
    D["DobbySymbolResolver"]
    E["get_func_svc_offset"]
    
    B -->|"1. Find sensitive functions"| D
    B -->|"2. Find SVC offsets"| E
    B -->|"3. Register SVC monitors"| F["supervisor_call_monitor_register_svc"]
    B -->|"4. Hook sysctl"| G["DobbyHook"]
    B -->|"5. Register handler"| H["supervisor_call_monitor_register_handler"]
    
    C -->|"Monitor syscalls"| I{"Is ptrace/exit?"}
    I -->|"Yes"| J["Modify parameters"]
    I -->|"No"| K["Continue execution"]
    
    L["fake_sysctl"] -->|"Modify struct kinfo_proc"| M["Remove P_TRACED flag"]
```

Sources: [builtin-plugin/SupervisorCallMonitor/sensitive_api_monitor.cc:12-40](), [builtin-plugin/SupervisorCallMonitor/sensitive_api_monitor.cc:54-63](), [builtin-plugin/SupervisorCallMonitor/sensitive_api_monitor.cc:65-95]()

The sensitive API monitor:
1. Targets specific APIs like `ptrace` (with `PT_DENY_ATTACH`) and `exit`
2. Modifies parameters of sensitive calls to bypass anti-debugging measures
3. Hooks the `sysctl` function to hide the fact that the process is being traced
4. Finds SVC instructions in the targeted functions and monitors them

## Usage Examples

### Initializing the Monitor

```c
// Initialize the Supervisor Call Monitor
supervisor_call_monitor_init();

// Register standard syscall monitoring
supervisor_call_monitor_register_syscall_call_log_handler();

// Register Mach syscall monitoring
supervisor_call_monitor_register_mach_syscall_call_log_handler();

// Register sensitive API monitoring
supervisor_call_monitor_register_sensitive_api_handler();
```

### Custom Handler Registration

```c
// Define a custom handler
void my_syscall_handler(DobbyRegisterContext *ctx, const InterceptEntry *info) {
    int syscall_num = ctx->general.regs.x16;
    // Process the syscall
}

// Register the handler
supervisor_call_monitor_register_handler(my_syscall_handler);
```

### Monitoring Specific Binaries

```c
// Monitor the main application
supervisor_call_monitor_register_main_app();

// Monitor system kernel functions
supervisor_call_monitor_register_system_kernel();

// Monitor a specific binary module
void *module_header = /* obtain module header */;
supervisor_call_monitor_register_image(module_header);
```

## Integration with Dobby Framework

The Supervisor Call Monitor leverages Dobby's instrumentation capabilities to intercept system calls without modifying the original instructions. It uses:

1. `DobbyInstrument`: To insert monitoring at SVC instruction locations
2. `DobbyHook`: To replace sensitive API functions like `sysctl`
3. The register context API: To access CPU registers during system calls

```mermaid
graph TD
    A["Supervisor Call Monitor"]
    B["Dobby Core"]
    C["DobbyInstrument"]
    D["DobbyHook"]
    E["InterceptEntry"]
    F["DobbyRegisterContext"]
    
    A -->|"Uses"| C
    A -->|"Uses"| D
    A -->|"Receives"| E
    A -->|"Accesses"| F
    
    C -->|"Part of"| B
    D -->|"Part of"| B
    E -->|"Part of"| B
    F -->|"Part of"| B
    
    A -->|"Registers handlers for"| G["SVC instructions (0xd4001001)"]
    A -->|"Hooks"| H["Sensitive functions (ptrace, sysctl)"]
    
    I["System call handlers"] -->|"Registered with"| A
```

Sources: [builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.cc:59](), [builtin-plugin/SupervisorCallMonitor/sensitive_api_monitor.cc:92]()

By leveraging Dobby's core functionality, the Supervisor Call Monitor can efficiently intercept system calls with minimal overhead, making it suitable for runtime analysis and debugging of iOS and macOS applications.

---

# Page: Objective-C Runtime Replace

# Objective-C Runtime Replace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builtin-plugin/ImportTableReplace/CMakeLists.txt](builtin-plugin/ImportTableReplace/CMakeLists.txt)
- [builtin-plugin/ObjcRuntimeReplace/CMakeLists.txt](builtin-plugin/ObjcRuntimeReplace/CMakeLists.txt)
- [builtin-plugin/ObjcRuntimeReplace/dobby_objc_message_hook.mm](builtin-plugin/ObjcRuntimeReplace/dobby_objc_message_hook.mm)
- [scripts/platform_builder.py](scripts/platform_builder.py)
- [source/Backend/UserMode/UnifiedInterface/semaphore.cc](source/Backend/UserMode/UnifiedInterface/semaphore.cc)
- [source/InstructionRelocation/x86/x86_insn_decode/x86_insn_decode.c](source/InstructionRelocation/x86/x86_insn_decode/x86_insn_decode.c)

</details>



## Purpose and Scope

The Objective-C Runtime Replace plugin provides a specialized hooking mechanism for Objective-C methods. Unlike Dobby's core function hooking that operates at the assembly level, this plugin leverages the Objective-C runtime's dynamic nature to replace method implementations directly. This approach, commonly known as "method swizzling" in Objective-C development, allows for intercepting method calls to existing Objective-C classes with custom code.

Sources: [builtin-plugin/ObjcRuntimeReplace/dobby_objc_message_hook.mm:1-40]()

## Architecture Overview

The Objective-C Runtime Replace plugin is designed as a thin wrapper around Objective-C runtime functions, providing a simpler interface for method swizzling operations that integrate with the Dobby framework.

### Diagram: ObjcRuntimeReplace in Dobby Framework

```mermaid
graph TD
    A["Dobby Core"] --> B["Plugin System"]
    B --> C["ObjcRuntimeReplace Plugin"]
    C --> D["DobbyHookMessageEx()"]
    C --> E["DobbyMessageMethodResolver()"]
    
    D --> F["Objective-C Runtime API"]
    E --> F
    
    F --> G["objc_getClass()"]
    F --> H["sel_registerName()"]
    F --> I["class_getInstanceMethod()"]
    F --> J["class_getClassMethod()"]
    F --> K["method_setImplementation()"]
    F --> L["method_getImplementation()"]
```

Sources: [builtin-plugin/ObjcRuntimeReplace/dobby_objc_message_hook.mm:1-40](), [builtin-plugin/ObjcRuntimeReplace/CMakeLists.txt:1-7]()

## API Functions

The plugin provides two primary functions:

### DobbyHookMessageEx

This function replaces an Objective-C method implementation with a custom one and optionally returns the original implementation.

```c
void DobbyHookMessageEx(
    const char *class_name,    // Target class name
    const char *selector_name, // Target method name
    void *fake_impl,           // Your replacement implementation
    void **out_orig_impl       // Pointer to receive the original implementation (optional)
);
```

The implementation follows these steps:
1. Obtains a reference to the class using `objc_getClass`
2. Registers the selector with `sel_registerName`
3. Looks up the method in the class hierarchy (instance method first, then class method)
4. Replaces the implementation with `method_setImplementation`
5. Returns the original implementation via the `out_orig_impl` parameter if provided

Sources: [builtin-plugin/ObjcRuntimeReplace/dobby_objc_message_hook.mm:8-25]()

### DobbyMessageMethodResolver

This function finds and returns the implementation address of an Objective-C method without modifying it.

```c
void *DobbyMessageMethodResolver(
    const char *class_name,    // Target class name
    const char *selector_name  // Target method name
);
```

The implementation:
1. Obtains a reference to the class using `objc_getClass`
2. Registers the selector with `sel_registerName`
3. Looks up the method in the class hierarchy
4. Returns the implementation address via `method_getImplementation` or NULL if not found

Sources: [builtin-plugin/ObjcRuntimeReplace/dobby_objc_message_hook.mm:27-40]()

## Method Swizzling Process

### Diagram: Objective-C Method Swizzling Workflow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Hook as "DobbyHookMessageEx"
    participant Runtime as "Objective-C Runtime"
    participant Class as "Class Method Table"
    
    App->>Hook: DobbyHookMessageEx("NSView", "drawRect:", myImpl, &origImpl)
    Hook->>Runtime: objc_getClass("NSView")
    Runtime-->>Hook: Return NSView class object
    Hook->>Runtime: sel_registerName("drawRect:")
    Runtime-->>Hook: Return selector
    Hook->>Runtime: class_getInstanceMethod(class, sel)
    alt Instance method found
        Runtime-->>Hook: Return Method object
    else Instance method not found
        Hook->>Runtime: class_getClassMethod(class, sel)
        Runtime-->>Hook: Return Method object or NULL
    end
    
    Hook->>Class: method_setImplementation(method, myImpl)
    Class-->>Hook: Return original implementation
    Hook-->>App: Store original implementation in *out_orig_impl
    
    Note over App,Class: Later when method is called...
    
    App->>Class: [object drawRect:rect]
    Class->>Hook: Execute myImpl
    Hook->>Class: Call original implementation (optional)
```

Sources: [builtin-plugin/ObjcRuntimeReplace/dobby_objc_message_hook.mm:8-25]()

## Implementation Details

The plugin is implemented as an Objective-C++ (.mm) file and depends on the Foundation framework, indicating it's designed specifically for Apple platforms (macOS, iOS, etc.) that support Objective-C.

### Key Technical Points

1. **Error Handling**: The plugin includes basic error handling, checking if methods exist and skipping the hook if they don't.

2. **Method Resolution Order**: When looking for a method to hook, it first checks for instance methods and falls back to class methods.

3. **Implementation Mechanism**: The plugin uses `method_setImplementation` rather than directly modifying the method list, which is a safer approach that works with the runtime's caching mechanisms.

### Build Configuration

The plugin is built as a separate library target in the Dobby build system:

```
add_library(objc_runtime_replace
  dobby_objc_message_hook.mm
)

target_link_libraries(objc_runtime_replace
  "-framework Foundation"
)
```

Sources: [builtin-plugin/ObjcRuntimeReplace/CMakeLists.txt:1-7]()

## Comparison with Core Dobby Hooking

| Feature | Core Dobby Hooking | Objective-C Runtime Replace |
|---------|--------------------|-----------------------------|
| Target | Any function address | Objective-C methods only |
| Mechanism | Inline hook at assembly level | Method table modification |
| Platforms | Cross-platform | Apple platforms only |
| Dependencies | None | Objective-C runtime |
| Complexity | Requires understanding of assembly | Simpler, higher-level API |
| Performance | Potentially more overhead | Very efficient (direct table swap) |
| Resilience | May break with code updates | More resilient to runtime changes |

Sources: [builtin-plugin/ObjcRuntimeReplace/dobby_objc_message_hook.mm:1-40]()

## Usage Example

Here's how you might use this plugin to hook the `-[UIViewController viewDidLoad]` method:

```objective-c
// Define the replacement implementation
void my_viewDidLoad(id self, SEL _cmd) {
    printf(">> viewDidLoad called on %s\n", object_getClassName(self));
    
    // Call the original implementation
    ((void (*)(id, SEL))original_viewDidLoad)(self, _cmd);
    
    printf("<< viewDidLoad completed\n");
}

// Store the original implementation
void *original_viewDidLoad = NULL;

// Hook the method
DobbyHookMessageEx("UIViewController", "viewDidLoad", (void *)my_viewDidLoad, &original_viewDidLoad);
```

Sources: [builtin-plugin/ObjcRuntimeReplace/dobby_objc_message_hook.mm:8-25]()

## Limitations and Considerations

1. **Platform Specificity**: Only works on platforms with Objective-C runtime (primarily Apple platforms).

2. **Swift Compatibility**: Cannot directly hook Swift methods unless they're exposed to Objective-C.

3. **Method Existence**: Target methods must exist in the class or its superclasses.

4. **Signature Matching**: Replacement implementation must have the same signature as the original method to avoid crashes.

5. **Thread Safety**: While the Objective-C runtime operations are generally thread-safe, care should be taken when hooking methods that might be called during the hooking process.

Sources: [builtin-plugin/ObjcRuntimeReplace/dobby_objc_message_hook.mm:1-40]()

## Related Systems

The Objective-C Runtime Replace plugin is part of Dobby's plugin system. For more general function hooking capability, see [Core Architecture](#2) and [Function Hooking](#3).

---

# Page: Platform Support

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/auto_source_group.cmake](cmake/auto_source_group.cmake)
- [cmake/build_environment_check.cmake](cmake/build_environment_check.cmake)
- [cmake/platform/platform-darwin.cmake](cmake/platform/platform-darwin.cmake)
- [cmake/xcode_generator_helper.cmake](cmake/xcode_generator_helper.cmake)
- [source/Backend/KernelMode/ExecMemory/clear-cache-tool-all.c](source/Backend/KernelMode/ExecMemory/clear-cache-tool-all.c)
- [source/Backend/KernelMode/ExecMemory/code-patch-tool-darwin.cc](source/Backend/KernelMode/ExecMemory/code-patch-tool-darwin.cc)
- [source/Backend/KernelMode/PlatformUtil/Darwin/ProcessRuntimeUtility.cc](source/Backend/KernelMode/PlatformUtil/Darwin/ProcessRuntimeUtility.cc)
- [source/Backend/KernelMode/UnifiedInterface/platform-darwin.cc](source/Backend/KernelMode/UnifiedInterface/platform-darwin.cc)

</details>



## Purpose and Scope

This document details the cross-platform capabilities of the Dobby framework, describing the supported operating systems, architectures, and platform-specific implementations. This page provides an overview of how Dobby achieves its multi-platform design goals and explains the underlying mechanisms that enable consistent function hooking across diverse environments. For specific implementation details of individual platforms, see [Darwin (macOS/iOS) Support](#9.1) and [Android/Linux Support](#9.2).

## Supported Platforms and Architectures

Dobby has been designed from the ground up to work across multiple platforms and processor architectures, providing a unified API for runtime code manipulation regardless of the underlying system.

### Operating Systems

Dobby currently supports the following operating systems:

| Operating System | Support Level | Notes |
|------------------|--------------|-------|
| Darwin (macOS/iOS) | Full | Includes support for both user mode and kernel mode |
| Android | Full | User mode only |
| Linux | Full | User mode only |
| Windows | Basic | Limited feature set compared to other platforms |

### CPU Architectures

| Architecture | 32-bit | 64-bit | Notes |
|--------------|--------|--------|-------|
| ARM | ✓ | ✓ (ARM64) | ARM64 has enhanced feature support |
| x86 | ✓ | ✓ (x86_64) | Full support on all platforms |
| PowerPC | - | Limited | Not fully supported, limited functionality |

### Compiler Support

Dobby is compatible with the following compilers:

- Clang/AppleClang
- GCC
- MSVC (for Windows builds)

Sources: [cmake/build_environment_check.cmake:10-21]()

## Platform Detection System

Dobby implements a robust platform detection system during the build process to automatically configure platform-specific components and optimizations.

### Platform Detection Flow

```mermaid
flowchart TD
    A["Build Process Start"] --> B["Compiler Detection"]
    B --> C{"Compiler Type?"}
    C -->|"Clang/AppleClang"| D["Set COMPILER.Clang=1"]
    C -->|"GCC"| E["Set COMPILER.Gcc=1"]
    C -->|"MSVC"| F["Set COMPILER.MSVC=1"]
    
    D --> G["Processor Architecture Detection"]
    E --> G
    F --> G
    
    G --> H{"Architecture Type?"}
    H -->|"x86_64/AMD64"| I["Set PROCESSOR.X86_64=1"]
    H -->|"i686/i386/x86"| J["Set PROCESSOR.X86=1"]
    H -->|"arm64/aarch64"| K["Set PROCESSOR.AARCH64=1"]
    H -->|"arm"| L["Set PROCESSOR.ARM=1"]
    
    I --> M["Operating System Detection"]
    J --> M
    K --> M
    L --> M
    
    M --> N{"System Type?"}
    N -->|"Android"| O["Set SYSTEM.Android=1"]
    N -->|"Windows"| P["Set SYSTEM.Windows=1"]
    N -->|"Linux"| Q["Set SYSTEM.Linux=1"]
    N -->|"iOS"| R["Set SYSTEM.iOS=1 & SYSTEM.Darwin=1"]
    N -->|"macOS"| S["Set SYSTEM.macOS=1 & SYSTEM.Darwin=1"]
    N -->|"Darwin"| T{"Processor?"}
    
    T -->|"ARM/ARM64"| U["Set SYSTEM.iOS=1 & SYSTEM.Silicon=1"]
    T -->|"x86/x86_64"| V["Set SYSTEM.macOS=1"]
    
    U --> W["Configure Platform-Specific Components"]
    V --> W
    O --> W
    P --> W
    Q --> W
    R --> W
    S --> W
```

Sources: [cmake/build_environment_check.cmake:11-83]()

## Platform-Specific Components

Dobby maintains separate implementations for platform-specific functionality while sharing common core components across all platforms.

### Component Organization by Platform

```mermaid
graph TD
    subgraph "Core Components"
        A["InterceptRouting"]
        B["InstructionRelocation"]
        C["TrampolineBridge"]
        D["MemoryAllocator"]
    end
    
    subgraph "Platform-Specific Components"
        E["Symbol Resolution"]
        F["Memory Protection"]
        G["Thread Management"]
        H["Executable Parsing"]
    end
    
    subgraph "Darwin Implementations"
        I["Mach-O Parser"]
        J["darwin-x64.cc"]
        K["darwin-arm64.cc"]
        L["KernelMode Support"]
    end
    
    subgraph "Linux/Android Implementations"
        M["ELF Parser"]
        N["linux-x64.cc"]
        O["linux-arm64.cc"]
    end
    
    subgraph "Windows Implementations"
        P["PE Parser"]
        Q["windows-x64.cc"]
    end
    
    A --> E
    B --> E
    E --> I
    E --> M
    E --> P
    
    F --> J
    F --> K
    F --> N
    F --> O
    F --> Q
    
    G --> J
    G --> K
    G --> N
    G --> O
    G --> Q
    
    H --> I
    H --> M
    H --> P
```

Sources: [cmake/platform/platform-darwin.cmake:1-30]()

## Darwin-Specific Support

Darwin platforms (macOS and iOS) receive extensive support in Dobby, including both user mode and kernel mode operation. The framework is packaged as a native macOS/iOS framework with proper versioning and identity settings.

### Darwin-Specific Features

- Framework-based packaging with versioning
- Support for both Intel and Apple Silicon architectures
- Kernel mode execution capabilities
- Special handling for the iOS/macOS dyld shared cache
- Several Darwin-specific plugins:
  - Dyld2HideLibrary
  - ObjcRuntimeHook
  - SupervisorCallMonitor (ARM64 only)

### Darwin Framework Configuration

```mermaid
graph LR
    A["DobbyX Framework"] --> B["Framework Version: A"]
    A --> C["Bundle ID: com.dobby.dobby"]
    A --> D["Version: 1.0.0"]
    A --> E["Compatibility Version: 1.0.0"]
    A --> F["Public Header: dobby.h"]
    A --> G["Code Sign Identity: Apple Development"]
    
    subgraph "Platform-Specific Plugins"
        H["Dyld2HideLibrary"]
        I["ObjcRuntimeHook"]
        J["SupervisorCallMonitor (ARM64)"]
    end
    
    A --> H
    A --> I
    A --> J
```

Sources: [cmake/platform/platform-darwin.cmake:4-29]()

## Android and Linux Support

Android and Linux platforms are supported through ELF binary format handlers and Linux-specific system calls.

### Key Android/Linux Components

- ELF symbol resolution
- Linux-specific memory protection
- Bionic and glibc compatibility
- ARM and x86 architecture support

## Windows Support

Windows support in Dobby includes PE executable format parsing and Windows-specific memory management calls.

## Cross-Platform Design Considerations

### Memory Management

Dobby's memory management system is designed to work across different platforms, handling variations in:

- Memory protection flags
- Page sizes
- Memory allocation mechanisms
- Virtual memory constraints

### Architecture-Specific Instruction Relocation

The instruction relocation system adapts to the specific requirements of each CPU architecture:

- ARM/ARM64: Handles PC-relative addressing, branch instructions
- x86/x64: Handles relative jumps, RIP-relative addressing
- Different instruction sizes and alignment requirements

### Platform Detection at Build Time

Dobby uses CMake to detect the host platform and configure the build appropriately:

1. Detects the compiler type (Clang, GCC, MSVC)
2. Identifies the target processor architecture
3. Determines the operating system
4. Sets appropriate compile-time definitions
5. Selects platform-specific source files for compilation

Sources: [cmake/build_environment_check.cmake:1-86](), [cmake/xcode_generator_helper.cmake:1-9]()

## Platform-Specific Limitations

While Dobby aims to provide consistent behavior across platforms, there are some platform-specific limitations:

| Platform | Limitation |
|----------|------------|
| Windows | Limited plugin support compared to Darwin |
| PowerPC | Limited/experimental support |
| Kernel Mode | Currently only supported on Darwin platforms |
| ARM32 | Some advanced hooking features may be limited |

## Building for Different Platforms

Dobby's build system automatically detects the target platform and configures the build accordingly. For cross-compilation, specific CMake variables can be set to override the automatic detection.

For more detailed information about building for specific platforms, see [Building and Integration](#10).

---

# Page: Darwin (macOS/iOS) Support

# Darwin (macOS/iOS) Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/auto_source_group.cmake](cmake/auto_source_group.cmake)
- [cmake/build_environment_check.cmake](cmake/build_environment_check.cmake)
- [cmake/platform/platform-darwin.cmake](cmake/platform/platform-darwin.cmake)
- [cmake/xcode_generator_helper.cmake](cmake/xcode_generator_helper.cmake)
- [source/Backend/KernelMode/ExecMemory/clear-cache-tool-all.c](source/Backend/KernelMode/ExecMemory/clear-cache-tool-all.c)
- [source/Backend/KernelMode/ExecMemory/code-patch-tool-darwin.cc](source/Backend/KernelMode/ExecMemory/code-patch-tool-darwin.cc)
- [source/Backend/KernelMode/PlatformUtil/Darwin/ProcessRuntimeUtility.cc](source/Backend/KernelMode/PlatformUtil/Darwin/ProcessRuntimeUtility.cc)
- [source/Backend/KernelMode/UnifiedInterface/platform-darwin.cc](source/Backend/KernelMode/UnifiedInterface/platform-darwin.cc)

</details>



## Purpose and Scope

This document details the Darwin-specific implementations within the Dobby framework, covering how Dobby provides function hooking support for Apple's macOS and iOS operating systems. The document explains platform detection, architecture considerations, memory management, and Darwin-specific plugins available in Dobby. For information about Android and Linux support, see [Android/Linux Support](#9.2).

## Platform Detection and Configuration

Dobby uses CMake to detect and configure build settings for Darwin platforms (macOS and iOS). The framework carefully distinguishes between different Darwin variants and processor architectures.

```mermaid
flowchart TD
    A["Darwin Detection"] --> B{"CMAKE_SYSTEM_NAME\nmatches 'Darwin'?"}
    B -->|Yes| C{"Processor Type?"}
    B -->|No| D["Other OS"]
    
    C -->|"ARM/ARM64"| E["Set SYSTEM.iOS and SYSTEM.Darwin"]
    C -->|"X86/X86_64"| F["Set SYSTEM.macOS and SYSTEM.Darwin"]
    
    B -->|"iOS"| G["Set SYSTEM.iOS and SYSTEM.Darwin"]
    B -->|"macOS"| H["Set SYSTEM.macOS and SYSTEM.Darwin"]
    
    I["Silicon Detection"] --> J{"DOBBY_BUILD_SILICON\nenabled?"}
    J -->|Yes| K["Set CMAKE_SYSTEM_PROCESSOR\nto CMAKE_OSX_ARCHITECTURES"]
    
    L["Architecture Detection"] --> M{"CMAKE_SYSTEM_PROCESSOR\nmatches?"}
    M -->|"amd64/x86_64"| N["Set PROCESSOR.X86_64"]
    M -->|"i686/i386/x86"| O["Set PROCESSOR.X86"]
    M -->|"arm64"| P["Set PROCESSOR.AARCH64"]
    M -->|"arm"| Q["Set PROCESSOR.ARM"]
```

Sources: [cmake/build_environment_check.cmake:57-83]()

## Darwin Framework Setup

On Darwin platforms, Dobby is configured as a framework with specific properties to ensure proper integration with macOS and iOS applications.

```mermaid
flowchart LR
    A["DobbyX Framework\nSetup"] --> B["Set Install Name Directory\n@rpath"]
    A --> C["Configure as Framework"]
    C --> D["Bundle Identifier:\ncom.dobby.dobby"]
    C --> E["Version: 1.0.0"]
    C --> F["Public Header:\ninclude/dobby.h"]
    A --> G["Code Signing Identity:\nApple Development"]
```

Sources: [cmake/platform/platform-darwin.cmake:1-22]()

## Darwin-Specific Components

Dobby implements several Darwin-specific components to handle the unique aspects of macOS and iOS operating systems.

```mermaid
flowchart TD
    A["Dobby Core"] --> B["Darwin-Specific\nImplementations"]
    
    B --> C["Memory Management"]
    B --> D["Symbol Resolution"]
    B --> E["Platform Utilities"]
    
    C --> F["code-patch-tool-darwin.cc"]
    D --> G["Mach-O Symbol\nResolution"]
    E --> H["ProcessRuntimeUtility.cc"]
    E --> I["platform-darwin.cc"]
    
    G --> J["Shared Cache\nSymbol Resolution"]
    G --> K["Regular Mach-O\nSymbol Resolution"]
```

Sources: 
- [source/Backend/KernelMode/ExecMemory/code-patch-tool-darwin.cc]()
- [source/Backend/KernelMode/PlatformUtil/Darwin/ProcessRuntimeUtility.cc]()
- [source/Backend/KernelMode/UnifiedInterface/platform-darwin.cc]()

## Memory Management

Darwin platforms have specific requirements for memory management, particularly regarding code execution permissions. Dobby includes dedicated tools for handling code patching on Darwin systems.

### Code Patching

The `code-patch-tool-darwin.cc` file implements Darwin-specific code patching functions that handle the unique memory protection and cache coherency requirements of macOS and iOS. This is essential for modifying code in memory, which is a fundamental operation in function hooking.

Sources: [source/Backend/KernelMode/ExecMemory/code-patch-tool-darwin.cc]()

## Darwin-Specific Plugins

Dobby includes several plugins specifically designed for Darwin platforms that extend its functionality to handle Darwin-specific features.

```mermaid
flowchart TD
    A["Darwin Plugins"] --> B{"Build Conditions"}
    B -->|"SYSTEM.Darwin AND\nBUILDING_PLUGIN AND\n!DOBBY_BUILD_KERNEL_MODE"| C["Enabled Plugins"]
    C --> D["Dyld2HideLibrary"]
    C --> E["ObjcRuntimeHook"]
    C --> F{"PROCESSOR.AARCH64?"}
    F -->|Yes| G["SupervisorCallMonitor"]
    
    D --> H["Hide libraries from\ndyld shared cache"]
    E --> I["Hook Objective-C\nruntime methods"]
    G --> J["Monitor system calls\non ARM64"]
```

Sources: [cmake/platform/platform-darwin.cmake:24-30]()

### Dyld2HideLibrary Plugin

This plugin provides functionality to hide libraries from the dyld shared cache, which can be useful for security or anti-detection purposes.

### ObjcRuntimeHook Plugin

The ObjcRuntimeHook plugin enables hooking into the Objective-C runtime methods, allowing for method swizzling and monitoring of Objective-C method calls.

### SupervisorCallMonitor Plugin

Available only on ARM64 architectures, this plugin allows monitoring system calls (supervisor calls) on iOS devices. This is particularly useful for security research and debugging.

## Architecture Considerations

Dobby supports both Intel-based (x86/x86_64) and ARM-based (ARM/ARM64) Darwin platforms, with specific optimizations for each architecture.

### Apple Silicon Support

Dobby includes specific support for Apple Silicon (M1/M2) processors through the `DOBBY_BUILD_SILICON` option, which properly configures the architecture settings for these newer ARM64-based Macs.

```mermaid
flowchart LR
    A["Darwin Architecture\nSupport"] --> B["Intel-based Macs\n(x86/x86_64)"]
    A --> C["ARM-based iOS\nDevices"]
    A --> D["Apple Silicon Macs\n(ARM64)"]
    
    B --> E["macOS Specific\nImplementations"]
    C --> F["iOS Specific\nImplementations"]
    D --> G["Silicon Specific\nImplementations"]
    
    E --> H["X86_64 Instruction\nRelocation"]
    F --> I["ARM/ARM64 Instruction\nRelocation"]
    G --> J["ARM64 Instruction\nRelocation"]
```

Sources: [cmake/build_environment_check.cmake:29-31](), [cmake/build_environment_check.cmake:40-45]()

## Integration with Xcode

Since many Darwin developers use Xcode as their development environment, Dobby includes specific support for Xcode project generation.

```mermaid
flowchart TD
    A["Xcode Integration"] --> B{"CMAKE_GENERATOR\n== Xcode?"}
    B -->|Yes| C["Configure Output Directories"]
    C --> D["Debug: build/Debug"]
    C --> E["Release: build/Release"]
```

Sources: [cmake/xcode_generator_helper.cmake:1-9]()

## Cache Management

For performance reasons, instruction cache management is important when modifying executable code. Dobby includes a basic implementation for cache clearing that is platform-agnostic.

Sources: [source/Backend/KernelMode/ExecMemory/clear-cache-tool-all.c:1-4]()

## Summary

Dobby provides comprehensive support for Darwin platforms, with specialized components for macOS and iOS. It handles the unique requirements of these platforms, including memory management, Mach-O symbol resolution, and integration with Darwin-specific features like the Objective-C runtime and dyld shared cache.

The framework supports both Intel and ARM architectures, with specific optimizations for Apple Silicon. It also provides plugins for enhanced Darwin-specific functionality, such as hiding libraries, hooking Objective-C methods, and monitoring system calls.

---

# Page: Android/Linux Support

# Android/Linux Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builtin-plugin/SymbolResolver/dobby_symbol_resolver.h](builtin-plugin/SymbolResolver/dobby_symbol_resolver.h)
- [source/Backend/UserMode/ExecMemory/code-patch-tool-posix.cc](source/Backend/UserMode/ExecMemory/code-patch-tool-posix.cc)

</details>



This document details the specific implementations and considerations for using Dobby on Android and Linux platforms. It covers the platform-specific code patching mechanisms, memory handling, and ELF symbol resolution that enable Dobby to function effectively in these environments. For information about Darwin (macOS/iOS) support, see [Darwin (macOS/iOS) Support](#9.1).

## Memory Management on Android/Linux

Android and Linux systems handle memory protection differently from other platforms. Dobby implements specific memory management mechanisms to allow for code patching and function hooking on these systems.

### Code Patching Implementation

The Android/Linux code patching implementation involves modifying memory permissions through the `mprotect` system call, applying the patch, and then restoring the original permissions.

```mermaid
sequenceDiagram
    participant "Application" as App
    participant "DobbyCodePatch" as DCP
    participant "Memory System" as Mem
    participant "CPU Cache" as Cache

    App->>DCP: Call DobbyCodePatch(address, buffer, buffer_size)
    DCP->>DCP: Calculate page boundaries
    DCP->>Mem: mprotect(pages, PROT_READ | PROT_WRITE | PROT_EXEC)
    DCP->>Mem: memcpy(address, buffer, buffer_size)
    DCP->>Mem: mprotect(pages, PROT_READ | PROT_EXEC)
    DCP->>Cache: ClearCache(patched_region)
    DCP->>App: Return success
```

The process follows these steps:
1. Calculate page boundaries for the memory region being patched
2. Change page permissions to allow writing (RWX)
3. Copy the patch buffer to the target address
4. Restore page permissions to their original state (RX)
5. Clear CPU instruction cache to ensure code changes take effect

Sources: [source/Backend/UserMode/ExecMemory/code-patch-tool-posix.cc:10-35]()

### Page Alignment and Protection

Memory pages in Android/Linux need careful handling to maintain security while enabling code modification.

```mermaid
graph TD
    subgraph "Memory Page Management"
        A["Target Address"] --> B["ALIGN_FLOOR(address, page_size)"]
        C["Patch Size"] --> D["Calculate End Page"]
        B --> E["Apply mprotect(RWX)"]
        D --> E
        E --> F["Apply Patch"]
        F --> G["Restore mprotect(RX)"]
        G --> H["Clear Instruction Cache"]
    end
```

Key aspects of memory page handling:
- Pages containing the target code are identified using page alignment (ALIGN_FLOOR)
- Multiple pages may need modification if the patch crosses page boundaries
- Permission changes are applied at page granularity
- Instruction cache is cleared after patching to avoid stale instructions

Sources: [source/Backend/UserMode/ExecMemory/code-patch-tool-posix.cc:12-32]()

## ELF Symbol Resolution

Android and Linux applications use the ELF (Executable and Linkable Format) binary format. Dobby provides specialized symbol resolution for ELF binaries to locate and hook functions.

### Symbol Resolution Process

```mermaid
graph TD
    A["DobbySymbolResolver"] --> B{"Is Android/Linux?"}
    B -->|Yes| C["ELF Symbol Resolution"]
    C --> D{"Try dlsym() first"}
    D -->|Success| E["Return Symbol Address"]
    D -->|Failure| F["Parse ELF Headers"]
    F --> G["Locate .dynsym Section"]
    G --> H["Search Symbol Table"]
    H -->|Found| E
    H -->|Not Found| I["Search in Dependencies"]
    I -->|Found| E
    I -->|Not Found| J["Return NULL"]
```

The symbol resolution process for Android/Linux:
1. First attempts to use the system's `dlsym()` function for symbol resolution
2. If that fails, Dobby parses the ELF headers directly
3. It searches for symbols in the dynamic symbol table (.dynsym)
4. If not found in the main binary, it can search in dependencies
5. Returns the symbol address if found, or NULL if not found

Sources: [builtin-plugin/SymbolResolver/dobby_symbol_resolver.h:11]()

## Platform-Specific Implementation Details

### Android-Specific Considerations

Android has several unique characteristics that affect how Dobby operates:

| Feature | Implementation Detail |
|---------|----------------------|
| SELinux | May restrict memory modifications; ensure appropriate permissions |
| Bionic libc | Android's C library implementation differs from glibc; Dobby handles these differences |
| JNI Integration | Dobby can be used from Java/Kotlin through JNI interfaces |
| ARM/ARM64 | Most Android devices use ARM architecture; Dobby has optimized ARM support |
| Memory restrictions | Some Android versions have stricter memory protections |

### Linux-Specific Considerations

Dobby supports various Linux environments, with these considerations:

| Feature | Implementation Detail |
|---------|----------------------|
| glibc vs. musl | Different C library implementations across Linux distributions |
| Multiple architectures | Support for x86, x64, ARM, ARM64 on Linux platforms |
| Security mechanisms | Handling of security features like ASLR and NX bits |
| Kernel versions | Dobby works across different Linux kernel versions |

## Integration in Android/Linux Projects

### Android Integration Example

To integrate Dobby in an Android project:

1. Include Dobby as a library in your native (NDK) build
2. Access the Dobby API through your native code
3. Use JNI to connect Java/Kotlin code with the Dobby functionality
4. Request appropriate permissions for memory modification

### Linux Integration Example

For Linux applications:

1. Link Dobby as a static or dynamic library
2. Include the Dobby headers in your application
3. Use the Dobby API to implement function hooking or code patching
4. Run with appropriate permissions (may require root for system libraries)

## Android/Linux Architecture Support

Dobby provides robust support across Android and Linux architectures:

```mermaid
graph TD
    subgraph "Android/Linux Architecture Support"
        A["Android/Linux Support"] --> B["ARM Support"]
        A --> C["ARM64 Support"]
        A --> D["x86 Support"]
        A --> E["x64 Support"]
        
        B --> F["ARM Instruction Relocation"]
        B --> G["ARM Trampolines"]
        
        C --> H["ARM64 Instruction Relocation"]
        C --> I["ARM64 Trampolines"]
        
        D --> J["x86 Instruction Relocation"]
        D --> K["x86 Trampolines"]
        
        E --> L["x64 Instruction Relocation"]
        E --> M["x64 Trampolines"]
        
        N["ELF Symbol Resolution"] --> A
        O["POSIX Memory APIs"] --> A
    end
```

The support matrix covers multiple instruction set architectures, with specialized implementations for:
- Instruction relocation specific to each architecture
- Trampoline generation optimized for each architecture
- Memory management tailored to platform requirements
- Symbol resolution mechanisms for ELF binaries

## Performance Considerations

When using Dobby on Android/Linux platforms, consider these performance factors:

1. **Memory Page Size**: Can affect the overhead of memory protection changes
2. **Cache Coherence**: Instruction cache clearing is necessary but has performance impact
3. **Symbol Resolution Time**: ELF parsing may be slower than native system calls
4. **Platform Security Features**: May introduce additional overhead

## Troubleshooting Common Issues

| Issue | Potential Solution |
|-------|-------------------|
| Segmentation fault | Check memory permissions; may need elevated privileges |
| Symbol not found | Verify library loading and symbol name/mangling |
| Hook not taking effect | Ensure instruction cache is cleared; check for JIT compilation |
| Permission denied | SELinux or other security mechanisms may be blocking operations |
| Crashes on newer Android | Check compatibility with the specific Android version |

By understanding these platform-specific implementations, developers can effectively use Dobby for function hooking and code patching across Android and Linux systems.

---

# Page: Building and Integration

# Building and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/Builder.yaml](.github/workflows/Builder.yaml)
- [README.md](README.md)
- [builtin-plugin/CMakeLists.txt](builtin-plugin/CMakeLists.txt)
- [cmake/auto_source_group.cmake](cmake/auto_source_group.cmake)
- [cmake/build_environment_check.cmake](cmake/build_environment_check.cmake)
- [cmake/compiler_and_linker.cmake](cmake/compiler_and_linker.cmake)
- [cmake/platform/platform-darwin.cmake](cmake/platform/platform-darwin.cmake)
- [cmake/xcode_generator_helper.cmake](cmake/xcode_generator_helper.cmake)
- [docs/compile.md](docs/compile.md)
- [scripts/Dockerfile](scripts/Dockerfile)
- [scripts/setup_linux_cross_compile.sh](scripts/setup_linux_cross_compile.sh)
- [scripts/setup_macos_cross_compile.sh](scripts/setup_macos_cross_compile.sh)

</details>



This document provides comprehensive instructions for building the Dobby framework from source and integrating it into your projects. It covers various build methods, configuration options, platform support, and integration approaches. For information about the underlying architecture of Dobby, see [Core Architecture](#2).

## Table of Contents

- [Build Requirements](#build-requirements)
- [Building Methods](#building-methods)
- [Platform-Specific Builds](#platform-specific-builds)
- [Build Configuration Options](#build-configuration-options)
- [Integration Methods](#integration-methods)
- [Troubleshooting](#troubleshooting)

## Build Requirements

To build Dobby from source, you'll need the following tools:

- **CMake** (version 3.25.2 recommended)
- **C++ Compiler** (Clang preferred, GCC supported)
- **Platform-specific toolchains**:
  - For iOS/macOS: Xcode
  - For Android: Android NDK (version r25b recommended)
  - For Linux cross-compilation: Various cross-compilers

```mermaid
graph TD
    subgraph "Build Tools"
        A["CMake"] --> B["Build System"]
        C["Compiler (Clang/GCC)"] --> B
        D["Platform Toolchains"] --> B
    end
    
    subgraph "Platform SDKs"
        E["iOS/macOS: Xcode"]
        F["Android: NDK r25b"]
        G["Linux: Cross-compilers"]
        H["Windows SDK"]
    end
    
    B --> I["Dobby Library"]
    E --> D
    F --> D
    G --> D
    H --> D
```

Sources: [README.md:11-13](), [docs/compile.md:1-3](), [.github/workflows/Builder.yaml:9-11]()

## Building Methods

Dobby provides multiple methods for building the framework:

### 1. Using Platform Builder Script

The simplest approach is to use the provided Python script that automates platform-specific builds:

```bash
python3 scripts/platform_builder.py --platform=<platform> --arch=<architecture>
```

Where:
- `<platform>` can be: `iphoneos`, `macos`, `android`, or `linux`
- `<architecture>` can be a specific architecture or `all` for all supported architectures

Sources: [docs/compile.md:25-53](), [.github/workflows/Builder.yaml:42-55](), [.github/workflows/Builder.yaml:87-99]()

### 2. Using CMake Directly

For more control over the build process, you can use CMake directly:

```bash
cd Dobby && mkdir cmake-build-host && cd cmake-build-host
cmake ..
make -j4
```

Sources: [docs/compile.md:55-63]()

## Platform-Specific Builds

Dobby supports cross-compilation for multiple platforms and architectures. Here's how to set up and build for each platform:

### macOS and iOS

```mermaid
flowchart LR
    subgraph "Build Process for macOS/iOS"
        A["Setup Environment"] --> B["Configure CMake"]
        B --> C["Compile Sources"]
        C --> D["Generate Framework"]
    end
    
    A --> |"scripts/setup_macos_cross_compile.sh"| A1["Install CMake & LLVM"]
    B --> |"platform_builder.py"| B1["Set Platform-specific Flags"]
    C --> C1["Build for Target Architecture"]
    D --> D1["Combine Libraries if Multiple Architectures"]
    
    A1 --> B
    B1 --> C
    C1 --> D
```

1. Set up the environment:
   ```bash
   sh scripts/setup_macos_cross_compile.sh
   ```

2. Build for macOS:
   ```bash
   python3 scripts/platform_builder.py --platform=macos --arch=all
   ```

3. Build for iOS:
   ```bash
   python3 scripts/platform_builder.py --platform=iphoneos --arch=all
   ```

For macOS-specific configuration, the build system creates a framework with appropriate properties as defined in [cmake/platform/platform-darwin.cmake:4-22]().

Sources: [scripts/setup_macos_cross_compile.sh:1-23](), [.github/workflows/Builder.yaml:72-100]()

### Linux

1. Set up the cross-compilation environment:
   ```bash
   sh scripts/setup_linux_cross_compile.sh
   ```

2. Build for Linux:
   ```bash
   python3 scripts/platform_builder.py --platform=linux --arch=all --cmake_dir=$HOME/opt/cmake-3.25.2 --llvm_dir=$HOME/opt/llvm-15.0.6
   ```

The script automatically installs necessary cross-compilation tools for different architectures (ARM, ARM64, x86, x86_64).

Sources: [scripts/setup_linux_cross_compile.sh:1-62](), [.github/workflows/Builder.yaml:28-56]()

### Android

1. Set up the environment (same as Linux setup):
   ```bash
   sh scripts/setup_linux_cross_compile.sh
   ```

2. Build for Android:
   ```bash
   python3 scripts/platform_builder.py --platform=android --arch=all --cmake_dir=$HOME/opt/cmake-3.25.2 --llvm_dir=$HOME/opt/llvm-15.0.6 --android_ndk_dir=$HOME/opt/ndk-r25b
   ```

The build system detects and configures for Android-specific requirements, such as different architecture ABIs.

Sources: [scripts/setup_linux_cross_compile.sh:53-62](), [.github/workflows/Builder.yaml:50-56]()

## Build Configuration Options

Dobby provides several CMake options to customize the build:

| Option | Description | Default |
|--------|-------------|---------|
| `DOBBY_GENERATE_SHARED` | Build as shared library instead of static | ON |
| `DOBBY_DEBUG` | Enable debug logging | OFF |
| `NearBranch` | Enable near branch trampoline | ON |
| `FullFloatingPointRegisterPack` | Save and pack all floating-point registers | OFF |
| `Plugin.SymbolResolver` | Enable symbol resolver functionality | ON |
| `Plugin.ImportTableReplace` | Enable import table replacement | OFF |
| `Plugin.Android.BionicLinkerUtil` | Enable Android bionic linker utilities | OFF |
| `DOBBY_BUILD_EXAMPLE` | Build examples | OFF |
| `DOBBY_BUILD_TEST` | Build tests | OFF |

You can set these options when configuring CMake:

```bash
cmake -DDOBBY_GENERATE_SHARED=OFF -DDOBBY_DEBUG=ON ..
```

These options affect compiler flags and the build process, as seen in [cmake/compiler_and_linker.cmake:6-40]().

Sources: [docs/compile.md:3-23](), [cmake/compiler_and_linker.cmake:1-54]()

## Integration Methods

There are several ways to integrate Dobby into your projects:

### CMake Integration (Recommended)

For projects using CMake, you can add Dobby as a subdirectory and link against it:

```cmake
# Add Dobby as a subdirectory
set(DOBBY_DIR path/to/Dobby)
macro(SET_OPTION option value)
  set(${option} ${value} CACHE INTERNAL "" FORCE)
endmacro()
SET_OPTION(DOBBY_DEBUG OFF)
SET_OPTION(DOBBY_GENERATE_SHARED OFF)
add_subdirectory(${DOBBY_DIR} dobby)

# Get Dobby include directories
get_property(DOBBY_INCLUDE_DIRECTORIES
  TARGET dobby
  PROPERTY INCLUDE_DIRECTORIES)

# Include Dobby headers
include_directories(
  ${DOBBY_INCLUDE_DIRECTORIES}
  $<TARGET_PROPERTY:dobby,INCLUDE_DIRECTORIES>
)

# Link against Dobby
target_link_libraries(your_target dobby)
```

```mermaid
graph TD
    subgraph "Your CMake Project"
        A["Your Application"] --> B["CMake Build System"]
        B --> C["Link with Dobby"]
    end
    
    subgraph "Dobby Integration"
        D["Set Dobby Options"]
        E["Include Dobby as Subdirectory"]
        F["Link Against Dobby"]
    end
    
    C --> D
    D --> E
    E --> F
    F --> G["Final Binary with Hooking Capabilities"]
```

Sources: [docs/compile.md:65-89]()

### Android Studio Integration

For Android Studio projects, add to your CMakeLists.txt:

```cmake
if(NOT TARGET dobby)
  set(DOBBY_DIR /path/to/Dobby)
  macro(SET_OPTION option value)
    set(${option} ${value} CACHE INTERNAL "" FORCE)
  endmacro()
  SET_OPTION(DOBBY_DEBUG OFF)
  SET_OPTION(DOBBY_GENERATE_SHARED OFF)
  add_subdirectory(${DOBBY_DIR} dobby)
  get_property(DOBBY_INCLUDE_DIRECTORIES
    TARGET dobby
    PROPERTY INCLUDE_DIRECTORIES)
  include_directories(
    .
    ${DOBBY_INCLUDE_DIRECTORIES}
    $<TARGET_PROPERTY:dobby,INCLUDE_DIRECTORIES>
  )
endif()

add_library(native-lib SHARED
  ${DOBBY_DIR}/examples/socket_example.cc
  native-lib.cpp)
```

Sources: [docs/compile.md:65-89]()

### Pre-built Binary Integration

For simpler integration, you can download pre-built binaries from the [releases page](https://github.com/jmpews/Dobby/releases/tag/latest) and link against them:

1. Download the appropriate release for your platform
2. Include the `dobby.h` header in your project
3. Link against the Dobby library

```mermaid
flowchart TD
    A["Download Pre-built Binary"] --> B["Include dobby.h in Your Code"]
    B --> C["Link Against libdobby.{so,dylib,dll}"]
    C --> D["Use Dobby API in Your Application"]
    
    D --> |"DobbyHook()"| E["Hook Functions"]
    D --> |"DobbyInstrument()"| F["Instrument Functions"]
    D --> |"DobbyCodePatch()"| G["Patch Code"]
```

Sources: [README.md:15-17](), [.github/workflows/Builder.yaml:62-70]()

## Cross-Compilation Support

Dobby's build system automatically handles architecture detection and appropriate compiler flags for cross-compilation. The process is managed through the `build_environment_check.cmake` module which detects:

1. **Compiler**: Clang, GCC, or MSVC
2. **Processor Architecture**: x86, x86_64, ARM, ARM64
3. **Operating System**: Android, Windows, Linux, iOS, macOS

Based on this detection, appropriate compiler and linker flags are set, enabling seamless cross-compilation for different targets.

| Target Platform | Architectures | Toolchain Used |
|-----------------|---------------|----------------|
| iOS | ARM, ARM64 | Xcode + iOS SDK |
| macOS | x86_64, ARM64 | Xcode + macOS SDK |
| Android | ARM, ARM64, x86, x86_64 | Android NDK |
| Linux | ARM, ARM64, x86, x86_64 | GCC/Clang + cross-compilers |
| Windows | x86, x86_64 | MSVC |

Sources: [cmake/build_environment_check.cmake:1-86](), [cmake/compiler_and_linker.cmake:10-33]()

## Troubleshooting

### Common Build Issues

1. **Missing Compiler/Tools**: Ensure you have installed all required tools as described in the setup scripts.

2. **Architecture Support**: Verify that your target architecture is supported by checking [cmake/build_environment_check.cmake:34-54]().

3. **CMake Configuration Errors**: Double-check CMake options and paths to ensure correctness.

4. **Integration Issues**: When integrating with your project, ensure that include directories and linking is properly configured.

For more complex issues, refer to the [Dobby Telegram group](https://t.me/dobby_group) mentioned in the README.

Sources: [README.md:3](), [cmake/build_environment_check.cmake:10-82]()

---

# Page: Logging System

# Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/mmap_file_util.h](common/mmap_file_util.h)
- [external/logging/logging.cc](external/logging/logging.cc)
- [external/logging/logging/logging.h](external/logging/logging/logging.h)
- [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc](source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc)
- [source/Backend/UserMode/UnifiedInterface/platform-posix.cc](source/Backend/UserMode/UnifiedInterface/platform-posix.cc)
- [source/MemoryAllocator/CodeMemBuffer.h](source/MemoryAllocator/CodeMemBuffer.h)
- [source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_bridge_arm64.asm](source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_bridge_arm64.asm)
- [source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_trampoline_arm64.asm](source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_trampoline_arm64.asm)
- [source/core/arch/x64/registers-x64.h](source/core/arch/x64/registers-x64.h)

</details>



## Overview

The Logging System in Dobby provides a structured framework for debug output, error reporting, and runtime monitoring. It offers multiple severity levels, configurable output destinations, and both C++ and C APIs to ensure compatibility across the entire codebase.

This page documents the logging architecture, implementation details, and how to use the system in Dobby's codebase.

Sources: [external/logging/logging/logging.h:1-10]()

## Architecture

The logging system is designed with a hierarchical structure centered around the `Logger` class, with supporting macros and C API functions to make logging accessible from any part of the codebase.

```mermaid
graph TD
    subgraph "Dobby Code"
        A["Application Code"]
    end
    
    subgraph "Logging Interfaces"
        B["LOG_* Macros"]
        C["logger_* C API"]
        D["Logger C++ Class"]
    end
    
    subgraph "Output Destinations"
        E["Console (printf)"]
        F["File (fwrite)"]
        G["Syslog"]
        H["Android Log"]
    end
    
    A -->|"DEBUG_LOG()/INFO_LOG()/etc"| B
    A -->|"logger_log_impl()"| C
    A -->|"Logger::Shared()->debug()"| D
    
    B --> D
    C --> D
    
    D -->|"output"| E
    D -->|"output"| F
    D -->|"if enable_syslog_"| G
    D -->|"if Android"| H
```

Sources: [external/logging/logging/logging.h:24-132](), [external/logging/logging/logging.h:162-195]()

### Logger Class

The core of the logging system is the `Logger` class which implements all logging functionality. It is typically accessed through a singleton instance retrieved via `Logger::Shared()`.

```mermaid
classDiagram
    class "Logger" {
        +LogLevel log_level_
        +const char* log_tag_
        +const char* log_file_
        +FILE* log_file_stream_
        +bool enable_time_tag_
        +bool enable_syslog_
        
        +Logger()
        +Logger(tag, file, level, enable_time_tag, enable_syslog)
        +static Logger* Shared()
        +setOptions(tag, file, level, enable_time_tag, enable_syslog)
        +logv(level, fmt, ap)
        +log(level, fmt, ...)
        +debug(fmt, ...)
        +info(fmt, ...)
        +warn(fmt, ...)
        +error(fmt, ...)
        +fatal(fmt, ...)
    }
```

Sources: [external/logging/logging/logging.h:24-132](), [external/logging/logging.cc:40-44]()

### Log Levels

The system defines five log levels in increasing order of severity:

| Level | Enum Value | Description | Usage |
|-------|------------|-------------|-------|
| DEBUG | LOG_LEVEL_DEBUG | Detailed debugging information | Development-time debugging |
| INFO | LOG_LEVEL_INFO | Informational messages | Runtime progress tracking |
| WARN | LOG_LEVEL_WARN | Warning conditions | Potential issues that aren't errors |
| ERROR | LOG_LEVEL_ERROR | Error conditions | Runtime errors that may allow recovery |
| FATAL | LOG_LEVEL_FATAL | Critical failures | Unrecoverable errors that terminate execution |

The `FATAL` level is unique in that it not only logs a message but also triggers a crash by attempting to write to an invalid memory address (`0x41414141`).

Sources: [external/logging/logging/logging.h:10-16](), [external/logging/logging/logging.h:192-196]()

### Logging Interfaces

The system provides three ways to log messages:

1. **C++ API**: Direct methods on the `Logger` class
2. **C API**: Functions that bridge to the C++ implementation
3. **Convenience Macros**: Simplified access that handles common cases

#### C++ API

```cpp
Logger::Shared()->debug("Processing address: %p", function_address);
Logger::Shared()->error("Failed operation: %s", error_string);
```

Sources: [external/logging/logging/logging.h:98-131]()

#### C API

```c
logger_log_impl(NULL, LOG_LEVEL_DEBUG, "Debug message: %d", value);
```

Sources: [external/logging/logging/logging.h:148-151](), [external/logging/logging.cc:138-146]()

#### Logging Macros

```c
DEBUG_LOG("Processing address: %p", function_address);
ERROR_LOG("Failed operation: %s", error_string);
```

The `ERROR_LOG` and `FATAL_LOG` macros automatically include file, line, and function information.

Sources: [external/logging/logging/logging.h:172-196]()

## Implementation Details

### Message Formatting and Output

When logging a message, the following process occurs:

1. **Level Check**: The message is only processed if its level is greater than or equal to the current log level
2. **Tag Insertion**: If a log tag is set, it is prepended to the message
3. **Time Tag**: If enabled, a timestamp is added
4. **Message Formatting**: The message is formatted using standard printf-style formatting
5. **Output Dispatch**: The formatted message is sent to configured output destinations

Sources: [external/logging/logging.cc:45-121]()

### Output Destinations

The logger can output to multiple destinations:

1. **Console**: Output via printf (default)
2. **File**: If a log file is specified
3. **Syslog**: If enabled (`enable_syslog_`)
4. **Android Log**: On Android platforms, logs are redirected to Android's logging system

Sources: [external/logging/logging.cc:102-120]()

### Platform-Specific Implementations

The logging system adapts to different platforms:

```mermaid
graph TD
    A["Logger::logv()"]
    
    B["File Output"]
    C["Console Output"]
    
    D["Apple Platform"]
    E["Android Platform"]
    F["Other Platforms"]
    
    A --> B
    A --> C
    
    A --> D
    A --> E
    A --> F
    
    D -->|"syslog()"| G["Darwin Syslog"]
    E -->|"__android_log_print()"| H["Android Logging System"]
    F -->|"printf()"| I["Standard Output"]
```

Sources: [external/logging/logging.cc:70-120]()

## Usage in Dobby

The logging system is used throughout Dobby for various purposes, with different log levels used appropriately.

### Error Reporting

```cpp
ERROR_LOG("mach error: %s", mach_error_string(kr));
ERROR_LOG("invalid argument");
```

Sources: [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc:18-21](), [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc:42-44]()

### Debug Information

```cpp
DEBUG_LOG("code patch %p won't use remap", address);
```

Sources: [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc:101-102]()

### Memory Management Errors

```cpp
ERROR_LOG("OSMemory::SetPermission: %s", ((const char *)strerror(errno)));
```

Sources: [source/Backend/UserMode/UnifiedInterface/platform-posix.cc:166-167]()

### Thread Creation Errors

```cpp
ERROR_LOG("pthread create failed");
```

Sources: [source/Backend/UserMode/UnifiedInterface/platform-posix.cc:90-91]()

## Configuration

The logging system can be configured in several ways:

### Setting Log Options

```cpp
// C API
logger_set_options(NULL, "DobbyHook", "dobby.log", LOG_LEVEL_INFO, true, false);

// C++ API
Logger::Shared()->setOptions("DobbyHook", "dobby.log", LOG_LEVEL_INFO, true, false);
```

Sources: [external/logging/logging/logging.h:53-61](), [external/logging/logging.cc:130-136]()

### Compile-Time Settings

Several compile-time options can modify logging behavior:

1. **DOBBY_LOGGING_DISABLE**: Completely disables all logging
2. **LOG_LEVEL**: Sets the default log level
3. **NO_FUNC_CALL_TRACE**: Disables function call tracing
4. **LOG_FUNCTION_IMPL**: Allows specifying a custom logging function

Sources: [external/logging/logging/logging.h:140-146](), [external/logging/logging/logging.h:198-204]()

## Advanced Features

### Function Call Tracing

The system provides a macro for tracing function calls:

```cpp
__FUNC_CALL_TRACE__();  // Logs function name and line number
```

Sources: [external/logging/logging/logging.h:198-204]()

### Special Macros

```cpp
UNIMPLEMENTED();  // Logs fatal error for unimplemented code
UNREACHABLE();    // Logs fatal error for unreachable code
```

Sources: [external/logging/logging/logging.h:207-208]()

## Integration with Dobby Framework

The logging system is deeply integrated into the Dobby framework, providing visibility into operations at all levels:

```mermaid
graph TD
    subgraph "Dobby Core Components"
        A["InterceptRouting"]
        B["SymbolResolver"]
        C["InstructionRelocation"]
        D["TrampolineBridge"]
        E["MemoryAllocator"]
    end
    
    subgraph "Logging System"
        F["Logger::Shared()"]
        G["DEBUG_LOG()"]
        H["INFO_LOG()"]
        I["WARN_LOG()"]
        J["ERROR_LOG()"]
        K["FATAL_LOG()"]
    end
    
    A -->|"Error reporting"| J
    A -->|"Debug info"| G
    
    B -->|"Symbol resolution failures"| J
    B -->|"Resolution success"| H
    
    C -->|"Relocation issues"| J
    
    D -->|"Bridge generation"| G
    
    E -->|"Memory allocation failures"| J
    E -->|"Permission errors"| J
```

Sources: [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc:18-21](), [source/Backend/UserMode/UnifiedInterface/platform-posix.cc:166-167]()

## Performance Considerations

The logging system is designed to have minimal impact when not in use:

1. **Level Filtering**: Messages below the current log level are filtered at the macro level, avoiding function calls
2. **Compile-time Disabling**: All logging can be disabled with a compiler flag
3. **Format Processing**: Format processing only occurs if the message will be logged

Sources: [external/logging/logging/logging.h:162-170](), [external/logging/logging.cc:45-47]()

The Dobby logging system provides a powerful yet flexible way to gain visibility into the framework's operations while maintaining efficiency and performance.