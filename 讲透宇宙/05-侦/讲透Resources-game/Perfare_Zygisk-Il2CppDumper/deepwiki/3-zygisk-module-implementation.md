<!-- source: DeepWiki mcp.deepwiki.com · repo Perfare/Zygisk-Il2CppDumper · page 3 Zygisk Module Implementation · fetched 2026-11-16 -->

# Zygisk Module Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [module/src/main/cpp/game.h](module/src/main/cpp/game.h)
- [module/src/main/cpp/main.cpp](module/src/main/cpp/main.cpp)

</details>



This document describes the implementation of the Zygisk module in Zygisk-Il2CppDumper, detailing how the system integrates with Zygisk to inject into target game processes. For information about the IL2CPP dumping mechanism, see [Il2Cpp Dumping System](#2), and for architecture handling details, see [Architecture Handling](#4).

## Module Architecture

The Zygisk module implementation serves as the entry point for the IL2CPP dumping functionality, providing the hooks necessary to inject into target game processes. The module leverages Zygisk's API to integrate with the Zygote process, which is responsible for forking and initializing application processes on Android.

```mermaid
classDiagram
    class "zygisk::ModuleBase" {
        +onLoad(Api*, JNIEnv*)
        +preAppSpecialize(AppSpecializeArgs*)
        +postAppSpecialize(AppSpecializeArgs*)
        +preServerSpecialize(ServerSpecializeArgs*)
        +postServerSpecialize(ServerSpecializeArgs*)
    }
    
    class "MyModule" {
        -Api* api
        -JNIEnv* env
        -bool enable_hack
        -char* game_data_dir
        -void* data
        -size_t length
        +onLoad(Api*, JNIEnv*)
        +preAppSpecialize(AppSpecializeArgs*)
        +postAppSpecialize(AppSpecializeArgs*)
        -preSpecialize(const char*, const char*)
    }
    
    "zygisk::ModuleBase" <|-- "MyModule" : inherits
    
    note for "MyModule" "Registered via REGISTER_ZYGISK_MODULE macro"
```

Sources: [module/src/main/cpp/main.cpp:18-78](), [module/src/main/cpp/main.cpp:80]()

## Module Lifecycle

The Zygisk module follows a specific lifecycle with hooks into different stages of the application specialization process. This allows the module to identify target processes and inject code at the appropriate time.

```mermaid
sequenceDiagram
    participant "Zygote Process" as Zygote
    participant "MyModule" as Module
    participant "Target Game Process" as Game
    participant "hack_prepare" as Hack
    
    Zygote->>Module: Load module
    Note over Module: REGISTER_ZYGISK_MODULE(MyModule)
    Zygote->>Module: onLoad(api, env)
    Note over Module: Store api and env pointers
    
    Zygote->>Module: preAppSpecialize(args)
    Module->>Module: Extract package_name and app_data_dir
    Module->>Module: preSpecialize(package_name, app_data_dir)
    
    alt package_name == GamePackageName
        Note over Module: Set enable_hack = true
        Note over Module: Store app_data_dir
        alt Architecture is x86/x64
            Note over Module: Load ARM library from module dir
        end
    else Other application
        Module->>Module: Set option to close module library
    end
    
    Zygote->>Game: Fork process
    Zygote->>Module: postAppSpecialize(args)
    
    alt enable_hack == true
        Module->>Hack: Create and detach hack_thread
        Hack->>Game: Inject into game process
        Note over Game: IL2CPP dumping begins
    end
```

Sources: [module/src/main/cpp/main.cpp:20-38](), [module/src/main/cpp/main.cpp:48-77]()

## Module Components and Data Flow

The module implementation consists of several key components that work together to detect and inject into the target application.

| Component | Description | Location |
|-----------|-------------|----------|
| `MyModule` class | Main module class that implements the Zygisk ModuleBase interface | [main.cpp:18-78]() |
| `GamePackageName` | Constant defining the target game package name | [game.h:8]() |
| `hack_prepare` | Function called in a separate thread to start the IL2CPP dumping | Imported from [hack.h]() |
| Registration | Macro that registers the module with Zygisk | [main.cpp:80]() |

### Data Flow Diagram

```mermaid
flowchart TD
    subgraph "Zygisk Framework"
        A["Zygote Process"] --> B["Module Loading"]
        B --> C["App Specialization"]
    end
    
    subgraph "MyModule Implementation"
        D["onLoad()"] --> E["preAppSpecialize()"] 
        E --> F["preSpecialize()"]
        F --> G{"Target\nPackage?"}
        G -->|"Yes"| H["Enable Hack"]
        G -->|"No"| I["Disable Module"]
        
        H --> J["Store App Data Dir"]
        H --> K{"x86/x64\nArchitecture?"}
        K -->|"Yes"| L["Load ARM Library"]
        K -->|"No"| M["Continue"]
        
        L --> M
        J --> M
        
        M --> N["postAppSpecialize()"]
        N --> O{"Hack\nEnabled?"}
        O -->|"Yes"| P["Create hack_thread"]
        O -->|"No"| Q["Exit"]
    end
    
    C --> D
    P --> R["hack_prepare()"]
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style R fill:#f9f9f9
```

Sources: [module/src/main/cpp/main.cpp:18-80]()

## Target Application Detection

The module detects target applications by comparing the package name of each specializing app with the predefined `GamePackageName` constant in `game.h`. This process occurs in the `preSpecialize` method.

```mermaid
flowchart TD
    A["preAppSpecialize()"] --> B["Extract package_name from args"]
    A --> C["Extract app_data_dir from args"]
    B --> D["preSpecialize(package_name, app_data_dir)"]
    C --> D
    D --> E{["package_name == \nGamePackageName?"]}
    E -->|"Yes"| F["Log detection"]
    F --> G["enable_hack = true"]
    G --> H["Save app_data_dir"]
    H --> I{["Architecture\nis x86/x64?"]}
    I -->|"Yes"| J["Open ARM library from module dir"]
    J --> K["Map library into memory"]
    I -->|"No"| L["Continue"]
    K --> L
    E -->|"No"| M["Set option to close module library"]
    L --> N["End preSpecialize"]
    M --> N
```

Sources: [module/src/main/cpp/main.cpp:48-77](), [module/src/main/cpp/game.h:8]()

## Injection Process

When a target game is detected, the module injects code by creating a detached thread that runs the `hack_prepare` function. This occurs in the `postAppSpecialize` method, which is called after the application process has been forked from the Zygote.

```mermaid
flowchart TD
    A["postAppSpecialize()"] --> B{["enable_hack?"]}
    B -->|"Yes"| C["Create std::thread(hack_prepare, game_data_dir, data, length)"]
    C --> D["thread.detach()"]
    B -->|"No"| E["Return without action"]
    D --> F["hack_prepare begins execution in game process"]
    F --> G["IL2CPP dumping process"]
```

Sources: [module/src/main/cpp/main.cpp:33-38]()

## Architecture-Specific Library Handling

The module includes special handling for x86 and x86_64 architectures, where it loads ARM libraries to facilitate the IL2CPP dumping process through NativeBridge.

### Loading ARM Libraries on x86/x64 Devices

On x86 and x86_64 architectures, the module loads the appropriate ARM library (armeabi-v7a.so for x86, arm64-v8a.so for x86_64) from the module directory. This library is then mapped into memory and passed to the `hack_prepare` function.

| Architecture | ARM Library Path |
|--------------|------------------|
| x86 (32-bit) | zygisk/armeabi-v7a.so |
| x86_64 (64-bit) | zygisk/arm64-v8a.so |

Sources: [module/src/main/cpp/main.cpp:55-73]()

## Zygisk Integration

The module integrates with Zygisk through the Zygisk API provided by Magisk. The integration is facilitated by the `REGISTER_ZYGISK_MODULE` macro, which registers the module with the Zygisk framework.

```mermaid
flowchart TD
    A["REGISTER_ZYGISK_MODULE(MyModule)"] --> B["Zygisk loads module"]
    B --> C["Zygisk calls module lifecycle methods"]
    C --> D["onLoad(api, env)"]
    D --> E["preAppSpecialize(args)"]
    E --> F["App process is forked"]
    F --> G["postAppSpecialize(args)"]
    G --> H{["Target Game?"]}
    H -->|"Yes"| I["Injection and IL2CPP dumping"]
    H -->|"No"| J["Module is unloaded"]
```

Sources: [module/src/main/cpp/main.cpp:80](), [module/src/main/cpp/main.cpp:18-38]()

## Memory Management

The module carefully manages memory to avoid leaks and ensure proper cleanup:

1. String values from JNI are properly released after use
2. The `game_data_dir` is dynamically allocated and not explicitly freed (it's used by the detached thread)
3. For x86/x64 architectures, the ARM library is mapped into memory using `mmap()`
4. For non-target applications, the module requests that Zygisk unload it via the `DLCLOSE_MODULE_LIBRARY` option

Sources: [module/src/main/cpp/main.cpp:26-30](), [module/src/main/cpp/main.cpp:51-72](), [module/src/main/cpp/main.cpp:75-76]()

## Summary

The Zygisk module implementation in Zygisk-Il2CppDumper provides the foundation for injecting into target game processes through Zygisk's hooks into the Android Zygote process. The module:

1. Detects target applications by comparing package names
2. Handles architecture-specific requirements for x86/x64 devices
3. Creates a dedicated thread for the IL2CPP dumping process
4. Manages resources appropriately to avoid system impact on non-target applications

This implementation allows for clean integration with the Android system while providing the necessary functionality to perform IL2CPP metadata extraction from Unity games.

---

