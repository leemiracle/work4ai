<!-- source: DeepWiki mcp.deepwiki.com · repo Perfare/Zygisk-Il2CppDumper · page 4 Architecture Handling · fetched 2026-11-16 -->

# Architecture Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [module/src/main/cpp/hack.cpp](module/src/main/cpp/hack.cpp)
- [module/src/main/cpp/hack.h](module/src/main/cpp/hack.h)

</details>



This page documents how Zygisk-Il2CppDumper handles different CPU architectures on Android devices. The architecture handling component ensures the module works across ARM (32/64-bit) and x86 (32/64-bit) devices, using appropriate techniques to run ARM code on x86 devices when necessary.

For information about the general Zygisk module implementation, see [Zygisk Module Implementation](#3). For details about IL2CPP library loading specifically, see [Il2Cpp Library Loading](#4.2).

## Architecture Overview

The architecture handling system determines the host device's CPU architecture and adapts its execution strategy accordingly. For ARM devices, it runs natively, while for x86 devices, it attempts to use Android's NativeBridge (typically Houdini) to execute ARM code.

```mermaid
flowchart TD
    A["hack_prepare()"] -->|"Entry point"| B{"CPU Architecture?"}
    B -->|"ARM/AArch64"| C["Direct execution"]
    B -->|"x86/x86_64"| D["Try NativeBridge"]
    
    D -->|"Success"| E["Execute ARM code via NativeBridge"]
    D -->|"Failure"| F["Fall back to native execution"]
    
    C --> G["hack_start()"]
    E --> G
    F --> G
    
    G -->|"Locate and load"| H["libil2cpp.so"]
    H --> I["Initialize IL2CPP API"]
    I --> J["Dump IL2CPP metadata"]
```

Sources: [module/src/main/cpp/hack.cpp:189-201](), [module/src/main/cpp/hack.cpp:20-36]()

## Architecture Detection

The system uses preprocessor directives to detect the device architecture during compilation. Specific code paths are compiled based on whether the target is ARM or x86.

```mermaid
classDiagram
    class "Architecture Handler" {
        +hack_prepare(game_data_dir, data, length)
        +hack_start(game_data_dir)
        -NativeBridgeLoad(game_data_dir, api_level, data, length)
        -GetLibDir(vms)
        -GetNativeBridgeLibrary()
    }
    
    class "ARM Execution Path" {
        +JNI_OnLoad(vm, reserved)
        -Create detached thread
        -Run hack_start()
    }
    
    class "x86 Execution Path" {
        -Try NativeBridgeLoad()
        -Fall back to hack_start()
    }
    
    "Architecture Handler" <|-- "ARM Execution Path" : if __arm__ or __aarch64__
    "Architecture Handler" <|-- "x86 Execution Path" : if __i386__ or __x86_64__
```

Sources: [module/src/main/cpp/hack.cpp:189-201](), [module/src/main/cpp/hack.cpp:203-212]()

## Direct Execution (ARM Devices)

On ARM devices, the system can directly execute the dumping code. It creates a separate thread to avoid blocking the main application thread.

### JNI Entry Point for ARM

For ARM architectures, the system provides a JNI_OnLoad function that serves as the entry point when loaded as a shared library.

```
JNI_OnLoad
  ├── Receives JavaVM pointer and game data directory
  ├── Creates a detached thread running hack_start
  └── Returns JNI version (JNI_VERSION_1_6)
```

Sources: [module/src/main/cpp/hack.cpp:203-212]()

## NativeBridge Integration (x86 Devices)

On x86 devices, the system attempts to use Android's NativeBridge infrastructure to run ARM code. This is necessary because Unity's IL2CPP games often include only ARM native libraries, even when installed on x86 devices.

```mermaid
sequenceDiagram
    participant APP as "Application"
    participant HACK as "hack_prepare()"
    participant NB as "NativeBridgeLoad()"
    participant SYS as "Android System"
    participant HOU as "Houdini/NativeBridge"
    
    APP->>HACK: Call with game_data_dir
    HACK->>HACK: Detect x86 architecture
    HACK->>NB: Attempt NativeBridge loading
    Note over NB: Wait for Houdini initialization
    NB->>SYS: Get JavaVM via JNI_GetCreatedJavaVMs
    NB->>SYS: Get application library directory
    NB->>NB: Check if x86 library exists
    
    alt x86 library exists
        NB-->>HACK: Return false (no need for NativeBridge)
        HACK->>HACK: Call hack_start() directly
    else x86 library not found
        NB->>HOU: Load NativeBridge library
        NB->>NB: Create memory file descriptor
        NB->>NB: Copy ARM library to memory
        
        alt API level >= 26
            NB->>HOU: Call loadLibraryExt
        else API level < 26
            NB->>HOU: Call loadLibrary
        end
        
        NB->>HOU: Get JNI_OnLoad trampoline
        NB->>HOU: Execute ARM JNI_OnLoad
        NB-->>HACK: Return true (NativeBridge successful)
    end
```

Sources: [module/src/main/cpp/hack.cpp:114-187](), [module/src/main/cpp/hack.cpp:194-200]()

### NativeBridge Detection and Loading

The system first checks if NativeBridge (typically Houdini) is available on the device:

1. Tries to directly load `libhoudini.so`
2. If not found, queries the system property `ro.dalvik.vm.native.bridge` to determine the correct library
3. Loads the NativeBridge library and retrieves its interface functions

Sources: [module/src/main/cpp/hack.cpp:86-90](), [module/src/main/cpp/hack.cpp:144-149]()

### ARM Library Loading via NativeBridge

For executing ARM code on x86, the process involves:

1. Creating an in-memory file using `memfd_create`
2. Copying the ARM library data to this memory file
3. Using NativeBridge API to load the ARM library
4. Finding and calling the ARM library's JNI_OnLoad function via a trampoline

This approach varies slightly depending on the Android API level, with API 26+ using the newer `loadLibraryExt` function.

Sources: [module/src/main/cpp/hack.cpp:157-181]()

## Fallback Mechanism

If NativeBridge is unavailable or fails, the system falls back to attempting direct execution of `hack_start()`, which tries to load the IL2CPP library directly.

```mermaid
flowchart LR
    A["hack_start()"] -->|"Retry loop"| B{"libil2cpp.so found?"}
    B -->|"Yes"| C["Initialize IL2CPP API"]
    B -->|"No (after 10 attempts)"| D["Log failure and exit"]
    C --> E["Dump IL2CPP metadata"]
```

Sources: [module/src/main/cpp/hack.cpp:20-36]()

## NativeBridge Compatibility

The NativeBridge integration supports both older and newer Android versions:

| API Level | NativeBridge Function Used | Note |
|-----------|----------------------------|------|
| >= 26     | `loadLibraryExt`          | Supports namespaced loading |
| < 26      | `loadLibrary`             | Legacy function |

Sources: [module/src/main/cpp/hack.cpp:169-173]()

## Architecture-Specific Compilation

The code uses preprocessor directives to include or exclude certain functions based on the compilation target architecture:

```mermaid
flowchart TD
    A["hack.cpp compilation"] --> B{"Target architecture?"}
    
    B -->|"ARM/AArch64"| C["Include JNI_OnLoad function"]
    B -->|"x86/x86_64"| D["Exclude JNI_OnLoad function"]
    
    C --> E["Compile ARM-specific code"]
    D --> F["Compile x86-specific NativeBridge code"]
    
    E --> G["Final binary"]
    F --> G
```

Sources: [module/src/main/cpp/hack.cpp:194-200](), [module/src/main/cpp/hack.cpp:203-212]()

## Key Functions and Components

### NativeBridgeCallbacks Structure

The module defines a structure that maps to the NativeBridge API provided by the Android system:

```cpp
struct NativeBridgeCallbacks {
    uint32_t version;
    void *initialize;
    void *(*loadLibrary)(const char *libpath, int flag);
    void *(*getTrampoline)(void *handle, const char *name, const char *shorty, uint32_t len);
    // Additional fields...
    void *(*loadLibraryExt)(const char *libpath, int flag, void *ns);
};
```

This structure is crucial for accessing the NativeBridge functions needed to load and execute ARM code on x86 devices.

Sources: [module/src/main/cpp/hack.cpp:92-112]()

### Utility Functions

Several utility functions support the architecture handling process:

1. `GetLibDir` - Retrieves the application's native library directory using JNI
2. `GetNativeBridgeLibrary` - Gets the name of the NativeBridge implementation from system properties
3. `hack_prepare` - Main entry point that determines execution strategy based on architecture
4. `hack_start` - Attempts to load IL2CPP library and initialize dumping

Sources: [module/src/main/cpp/hack.cpp:38-84](), [module/src/main/cpp/hack.cpp:86-90](), [module/src/main/cpp/hack.cpp:189-201](), [module/src/main/cpp/hack.cpp:20-36]()

## Summary

The Architecture Handling component ensures Zygisk-Il2CppDumper works across different Android device architectures through:

1. Architecture detection at runtime
2. Direct execution on ARM devices
3. NativeBridge utilization for x86 devices
4. Fallback mechanisms when NativeBridge is unavailable
5. Adaptation to different Android API levels

This multi-layered approach allows the dumper to function in various environments, making it versatile for targeting Unity IL2CPP games regardless of the device's CPU architecture.

---

