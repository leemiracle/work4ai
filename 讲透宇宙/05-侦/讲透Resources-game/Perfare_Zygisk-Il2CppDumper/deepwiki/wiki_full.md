# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



Zygisk-Il2CppDumper is a specialized tool that extracts IL2CPP metadata from Unity games at runtime through the Zygisk module system. This tool enables the dumping of IL2CPP data even when the target application employs protection, encryption, or obfuscation techniques, making it valuable for reverse engineering and game analysis.

For detailed instructions on building the module, see [Building the Module](#5), and for installation guidance, refer to [Installation and Usage](#6).

## Purpose and Functionality

Zygisk-Il2CppDumper works by injecting code into a Unity game process when it starts, accessing the IL2CPP runtime directly in memory, and extracting type information, methods, fields, and properties into a structured C# class file. The tool operates at the Zygote process level, allowing it to intercept the target application before protection mechanisms activate.

```mermaid
flowchart TB
    subgraph "Execution Environment"
        A["Magisk with Zygisk"] --> B["Zygisk-Il2CppDumper Module"]
        B --> C["Target Unity Game Process"]
        C --> D["IL2CPP Runtime"]
        D --> E["Extracted Metadata"]
        E --> F["dump.cs Output File"]
    end
```

Sources: [README.md:1-2]()

## System Architecture

The system consists of several key components that work together to extract IL2CPP data:

```mermaid
flowchart TD
    subgraph "Module Components"
        A["MyModule (Zygisk Entry Point)"] --> B["hack_system (Architecture Handler)"]
        B --> C["il2cpp_dump_system (Metadata Extractor)"]
        D["GameConfig"] --> A
    end
    
    subgraph "Runtime Process"
        E["Zygote Process"] --> F["Target Game Process"]
        F --> G["libil2cpp.so"]
        G --> H["IL2CPP Metadata"]
    end
    
    A --> E
    C --> H
```

Key components include:
- **Zygisk Module**: Integrates with the Zygisk framework to inject code into target processes
- **Architecture Handler**: Manages execution across different CPU architectures
- **Metadata Extractor**: Core system that reads IL2CPP runtime data and generates C# representations
- **Target Configuration**: Specifies which game to target

Sources: [README.md:6-20]()

## Workflow Overview

The workflow for using Zygisk-Il2CppDumper follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant Magisk
    participant Module as "Zygisk-Il2CppDumper"
    participant Game as "Target Game"
    participant Files as "File System"
    
    User->>Magisk: Install module
    Note over User,Magisk: Zygisk must be enabled
    User->>Game: Launch game
    Game->>Magisk: Spawn process via Zygote
    Magisk->>Module: Load module into process
    Module->>Module: Check package name
    
    alt Matching target package
        Module->>Game: Inject dumping code
        Game->>Module: Access IL2CPP runtime
        Module->>Module: Extract metadata
        Module->>Files: Write dump.cs
        Note over Files: Located in /data/data/GamePackageName/files/
    else Non-target package
        Module->>Module: Skip injection
    end
```

Sources: [README.md:6-21]()

## Technical Capabilities

Zygisk-Il2CppDumper provides several key capabilities:

1. **Runtime Extraction**: Dumps IL2CPP metadata from running applications rather than static binaries
2. **Protection Bypass**: Works even when games implement anti-tampering measures
3. **Cross-Architecture Support**: Functions on various device architectures through NativeBridge
4. **Version Adaptation**: Handles different versions of Unity's IL2CPP runtime
5. **Non-Invasive Operation**: Extracts data without modifying the game's APK or requiring root file access

The result is a comprehensive `dump.cs` file containing class definitions, methods, properties, and fields from the IL2CPP runtime, which can be used for further analysis or to aid in development of game mods.

Sources: [README.md:1-2]()

## Extraction Process

The IL2CPP dumping process follows this sequence to extract metadata:

```mermaid
flowchart TD
    A["Initialize IL2CPP API"] --> B["Get IL2CPP Domain"]
    B --> C["Enumerate Assemblies"]
    C --> D["For each Assembly"]
    D --> E["Get Assembly Image"]
    E --> F["For each Class in Image"]
    F --> G["Extract Class Metadata"]
    G --> H["Extract Fields"]
    G --> I["Extract Properties"]
    G --> J["Extract Methods"]
    H & I & J --> K["Generate C# Representations"]
    K --> L["Write to dump.cs"]
```

The output is a single C# file containing class definitions that mirror the structure of the original IL2CPP code, making it valuable for understanding the game's internal functionality and organization.

Sources: [README.md:20-21]()

## System Requirements

- Magisk v24 or later with Zygisk enabled
- A rooted Android device
- Target Unity game using IL2CPP backend

The tool requires minimal configuration, with the primary customization being the specification of the target game's package name.

Sources: [README.md:6-7]()

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [module/src/main/cpp/il2cpp_dump.cpp](module/src/main/cpp/il2cpp_dump.cpp)

</details>



This page provides an overview of the core capabilities of Zygisk-Il2CppDumper. For information about system architecture, see [System Architecture](#1.2).

Zygisk-Il2CppDumper is a runtime metadata extraction tool for Unity games that use the IL2CPP backend. It leverages Zygisk to inject into target applications and extract IL2CPP type information, bypassing common protection, encryption, and obfuscation techniques.

## Feature Overview

```mermaid
graph TD
    A["Zygisk-Il2CppDumper"] --> B["Runtime Injection"]
    A --> C["Metadata Extraction"]
    A --> D["Cross-Version Compatibility"]
    A --> E["Architecture Support"]

    B --> B1["Zygisk Integration"]
    B --> B2["Process Detection"]
    B --> B3["Protection Bypass"]

    C --> C1["Class Information"]
    C --> C2["Field Details"]
    C --> C3["Property Details"]
    C --> C4["Method Details"]

    D --> D1["Pre-2018.3 Support"]
    D --> D2["2018.3+ Support"]

    E --> E1["ARM/AArch64 Support"]
    E --> E2["x86/x86_64 via NativeBridge"]
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:325-344](module/src/main/cpp/il2cpp_dump.cpp:325-344), [README.md:1-3](README.md:1-3)

## Core Metadata Extraction

The system extracts comprehensive IL2CPP metadata from Unity games at runtime, including:

| Metadata Type | Details Extracted | Implementation Reference |
|---------------|-------------------|--------------------------|
| Classes | Class name, namespace, inheritance, modifiers, type attributes | [il2cpp_dump.cpp:249-323]() |
| Fields | Name, type, modifiers, offsets, constant values (for enums) | [il2cpp_dump.cpp:197-247]() |
| Properties | Name, type, get/set accessors, modifiers | [il2cpp_dump.cpp:158-195]() |
| Methods | Name, return type, parameters, modifiers, memory addresses | [il2cpp_dump.cpp:95-156]() |

The extracted data is compiled into a comprehensive C# representation in the `dump.cs` file, providing a clear view of the application's structure.

Sources: [module/src/main/cpp/il2cpp_dump.cpp:249-323](module/src/main/cpp/il2cpp_dump.cpp:249-323), [module/src/main/cpp/il2cpp_dump.cpp:95-156](module/src/main/cpp/il2cpp_dump.cpp:95-156)

## Metadata Extraction Flow

```mermaid
sequenceDiagram
    participant Game as "Target Unity Game"
    participant Dumper as "il2cpp_dump"
    participant API as "IL2CPP API"
    participant Output as "dump.cs"

    Dumper->>API: il2cpp_domain_get()
    API->>Dumper: Return domain
    Dumper->>API: il2cpp_domain_get_assemblies()
    API->>Dumper: Return assemblies
    
    loop For each assembly
        Dumper->>API: il2cpp_assembly_get_image()
        API->>Dumper: Return image
        
        alt Version >= 2018.3
            Dumper->>API: il2cpp_image_get_class_count()
            API->>Dumper: Return class count
            loop For each class
                Dumper->>API: il2cpp_image_get_class()
                API->>Dumper: Return class
                Dumper->>Dumper: dump_type()
                Dumper->>Dumper: dump_field()
                Dumper->>Dumper: dump_property()
                Dumper->>Dumper: dump_method()
            end
        else Version < 2018.3
            Dumper->>API: Use reflection (Assembly.Load, GetTypes)
            API->>Dumper: Return types
            loop For each type
                Dumper->>Dumper: dump_type()
                Dumper->>Dumper: dump_field()
                Dumper->>Dumper: dump_property()
                Dumper->>Dumper: dump_method()
            end
        end
    end
    
    Dumper->>Output: Write extracted metadata
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:346-429](module/src/main/cpp/il2cpp_dump.cpp:346-429)

## Version Compatibility

Zygisk-Il2CppDumper supports extracting metadata from different versions of Unity's IL2CPP implementation:

1. **Unity 2018.3 and newer**:
   - Uses direct class access via `il2cpp_image_get_class` functions
   - Efficiently iterates through classes in each image
   - Implementation: [il2cpp_dump.cpp:357-372]()

2. **Pre-Unity 2018.3**:
   - Uses reflection-based approach through `Assembly.Load` and `Assembly.GetTypes`
   - Maintains compatibility with older Unity games
   - Implementation: [il2cpp_dump.cpp:373-418]()

This version-aware approach ensures the dumper works across a wide range of Unity games regardless of their underlying IL2CPP version.

Sources: [module/src/main/cpp/il2cpp_dump.cpp:357-372](module/src/main/cpp/il2cpp_dump.cpp:357-372), [module/src/main/cpp/il2cpp_dump.cpp:373-418](module/src/main/cpp/il2cpp_dump.cpp:373-418)

## Code Structure Reconstruction

```mermaid
graph TD
    subgraph "IL2CPP Metadata Extraction"
        A["il2cpp_dump()"] --> B["Get Assemblies"]
        B --> C["Get Images"]
        
        C --> D{"Version Check"}
        D -->|"≥ 2018.3"| E["Direct Class Access"]
        D -->|"< 2018.3"| F["Reflection-based Access"]
        
        E --> G["Process Classes"]
        F --> G
        
        G --> H["dump_type()"]
        H --> I["dump_field()"]
        H --> J["dump_property()"]
        H --> K["dump_method()"]
        
        I & J & K --> L["Generate C# Output"]
    end
```

The system reconstructs the complete class structure of the target application, including:

- **Type Information**: Class/struct/interface/enum declarations with proper modifiers and inheritance
- **Field Details**: Fields with their types, access modifiers, and memory offsets
- **Property Information**: Properties with proper get/set accessors
- **Method Signatures**: Complete method signatures with return types, parameters, and modifiers
- **Memory Mappings**: Provides RVA (Relative Virtual Address) and VA (Virtual Address) for methods

Sources: [module/src/main/cpp/il2cpp_dump.cpp:249-323](module/src/main/cpp/il2cpp_dump.cpp:249-323), [module/src/main/cpp/il2cpp_dump.cpp:346-429](module/src/main/cpp/il2cpp_dump.cpp:346-429)

## Runtime Protection Bypass

Unlike static IL2CPP dumpers that require decryption or deobfuscation of the application files, Zygisk-Il2CppDumper:

- Injects into the target process at runtime after the IL2CPP runtime has initialized
- Accesses the already loaded and decrypted IL2CPP metadata directly in memory
- Bypasses common anti-tampering protections by operating at the Zygisk level
- Works with games that employ file encryption, obfuscation, or integrity checks

This approach makes it effective against most commercial protection solutions used in mobile games.

Sources: [README.md:2](README.md:2)

## System Components Interaction

```mermaid
graph LR
    A["Magisk with Zygisk"] --> B["Zygisk-Il2CppDumper Module"]
    B --> C["Target Game Process"]
    C --> D["libil2cpp.so"]
    
    subgraph "Il2CppDumper Components"
        E["il2cpp_api_init()"] --> F["init_il2cpp_api()"]
        F --> G["IL2CPP API Functions"]
        E --> H["Wait for VM initialization"]
        H --> I["Thread attachment"]
        
        J["il2cpp_dump()"] --> K["Get assemblies"]
        K --> L["Process images"]
        L --> M["Extract types"]
        M --> N["Dump metadata"]
        N --> O["Write dump.cs"]
    end
    
    B --> E
    D --> G
    I --> J
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:325-344](module/src/main/cpp/il2cpp_dump.cpp:325-344), [module/src/main/cpp/il2cpp_dump.cpp:346-429](module/src/main/cpp/il2cpp_dump.cpp:346-429)

## Installation and Usage

The module can be easily integrated into your Magisk setup:

1. Install Magisk v24 or later with Zygisk enabled
2. Build the module with the target game package name
3. Install the module via Magisk
4. Start the target game - the `dump.cs` file will be automatically generated in `/data/data/GamePackageName/files/`

This streamlined process allows for quick analysis of IL2CPP-based games without manual decryption or extensive setup.

Sources: [README.md:6-21](README.md:6-21)

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [module/src/main/cpp/hack.cpp](module/src/main/cpp/hack.cpp)
- [module/src/main/cpp/il2cpp_dump.cpp](module/src/main/cpp/il2cpp_dump.cpp)
- [module/src/main/cpp/main.cpp](module/src/main/cpp/main.cpp)

</details>



This document outlines the architectural organization of the Zygisk-Il2CppDumper system, explaining how different components interact to extract IL2CPP metadata from Unity games at runtime. For information about the specific IL2CPP dumping process details, see [Il2Cpp Dumping System](#2).

## Overview

Zygisk-Il2CppDumper consists of three primary components that work together to inject into Unity games and extract IL2CPP metadata:

```mermaid
graph TD
    subgraph "Core Components"
        A["Zygisk Module<br>(main.cpp)"] --> B["Architecture Handler<br>(hack.cpp)"]
        B --> C["IL2CPP Dumper<br>(il2cpp_dump.cpp)"]
    end
    
    subgraph "Runtime Environment"
        D["Magisk with Zygisk"] --> A
        B --> E["Target Unity Game Process"]
        E --> F["libil2cpp.so"]
        C --> F
        C --> G["dump.cs Output"]
    end
```

Sources: [module/src/main/cpp/main.cpp](), [module/src/main/cpp/hack.cpp](), [module/src/main/cpp/il2cpp_dump.cpp]()

## Component Responsibilities

Each component in the architecture has specific responsibilities:

| Component | File | Main Responsibility |
|-----------|------|---------------------|
| Zygisk Module | main.cpp | Implements Zygisk interface, identifies target application, and initializes dumping process |
| Architecture Handler | hack.cpp | Manages architecture-specific behavior, loads IL2CPP library, and handles cross-architecture support |
| IL2CPP Dumper | il2cpp_dump.cpp | Extracts IL2CPP metadata and generates C# representation of types |

Sources: [module/src/main/cpp/main.cpp](), [module/src/main/cpp/hack.cpp](), [module/src/main/cpp/il2cpp_dump.cpp]()

## Execution Flow

The following diagram illustrates the execution flow from module loading to metadata extraction:

```mermaid
sequenceDiagram
    participant Magisk as "Magisk Zygisk"
    participant Module as "MyModule<br>(main.cpp)"
    participant Handler as "Architecture Handler<br>(hack.cpp)"
    participant Dumper as "IL2CPP Dumper<br>(il2cpp_dump.cpp)"
    participant Game as "Target Game"
    
    Magisk->>Module: onLoad()
    Magisk->>Module: preAppSpecialize()
    Module->>Module: Check package name
    
    alt Target Game Detected
        Module->>Module: enable_hack = true
        Module->>Module: Save game_data_dir
        
        alt x86 Architecture
            Module->>Module: Load ARM library for NativeBridge
        end
        
        Magisk->>Module: postAppSpecialize()
        Module->>Handler: hack_prepare()
        
        alt x86 Architecture
            Handler->>Handler: NativeBridgeLoad()
            Handler->>Handler: Use NativeBridge to run ARM code
        else ARM Architecture
            Handler->>Handler: hack_start()
        end
        
        Handler->>Game: Load libil2cpp.so
        Handler->>Dumper: il2cpp_api_init()
        Dumper->>Dumper: Initialize IL2CPP API functions
        Handler->>Dumper: il2cpp_dump()
        Dumper->>Dumper: Extract metadata
        Dumper->>Game: Write dump.cs to game data directory
    else Other Application
        Module->>Magisk: setOption(DLCLOSE_MODULE_LIBRARY)
    end
```

Sources: [module/src/main/cpp/main.cpp:19-78](), [module/src/main/cpp/hack.cpp:20-36](), [module/src/main/cpp/hack.cpp:189-201](), [module/src/main/cpp/il2cpp_dump.cpp:325-344](), [module/src/main/cpp/il2cpp_dump.cpp:346-429]()

## Key Components in Detail

### 1. Zygisk Module (main.cpp)

The `MyModule` class implements the Zygisk module interface, which is loaded by Magisk during app launch:

```mermaid
classDiagram
    class zygisk_ModuleBase {
        +onLoad(Api*, JNIEnv*)
        +preAppSpecialize(AppSpecializeArgs*)
        +postAppSpecialize(AppSpecializeArgs*)
        +preServerSpecialize(ServerSpecializeArgs*)
        +postServerSpecialize(ServerSpecializeArgs*)
    }
    
    class MyModule {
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
    
    zygisk_ModuleBase <|-- MyModule
```

This module:
1. Checks if the current app is the target game (defined in `game.h`)
2. If it's the target game, starts a detached thread running `hack_prepare`
3. For x86 architectures, loads ARM code to be executed via NativeBridge

Sources: [module/src/main/cpp/main.cpp:18-78]()

### 2. Architecture Handler (hack.cpp)

The architecture handler is responsible for:

```mermaid
flowchart TD
    A["hack_prepare()"] --> B{"Architecture?"}
    B -->|"ARM/AArch64"| C["hack_start()"]
    B -->|"x86/x86_64"| D["NativeBridgeLoad()"]
    D -->|"Success"| E["Run ARM code via NativeBridge"]
    D -->|"Failure"| C
    C --> F["Load libil2cpp.so"]
    F --> G["il2cpp_api_init()"]
    G --> H["il2cpp_dump()"]
```

Key functions:
- `hack_prepare`: Entry point that determines execution path based on architecture
- `hack_start`: Loads libil2cpp.so and initiates the dumping process
- `NativeBridgeLoad`: For x86 devices, attempts to use Android's NativeBridge to run ARM code

Sources: [module/src/main/cpp/hack.cpp:20-36](), [module/src/main/cpp/hack.cpp:114-187](), [module/src/main/cpp/hack.cpp:189-201]()

### 3. IL2CPP Dumper (il2cpp_dump.cpp)

The IL2CPP dumper extracts metadata from the game's IL2CPP runtime:

```mermaid
flowchart TD
    A["il2cpp_api_init()"] --> B["Find and initialize IL2CPP API functions"]
    B --> C["Wait for IL2CPP VM initialization"]
    C --> D["Attach to IL2CPP domain"]
    
    E["il2cpp_dump()"] --> F["Get IL2CPP domain"]
    F --> G["Get assemblies"]
    G --> H{"Version check"}
    
    H -->|">= 2018.3"| I["Use il2cpp_image_get_class"]
    H -->|"< 2018.3"| J["Use reflection (Assembly.Load)"]
    
    I --> K["Process each class"]
    J --> K
    
    K --> L["dump_type()"]
    L --> M["dump_field()"]
    L --> N["dump_property()"]
    L --> O["dump_method()"]
    
    M & N & O --> P["Write combined data to dump.cs"]
```

Key functions:
- `il2cpp_api_init`: Initializes the IL2CPP API by resolving function pointers
- `il2cpp_dump`: Extracts metadata from IL2CPP and generates C# code
- `dump_type`, `dump_field`, `dump_property`, `dump_method`: Extract specific metadata elements

Sources: [module/src/main/cpp/il2cpp_dump.cpp:28-39](), [module/src/main/cpp/il2cpp_dump.cpp:325-344](), [module/src/main/cpp/il2cpp_dump.cpp:346-429](), [module/src/main/cpp/il2cpp_dump.cpp:249-323]()

## Cross-Architecture Support

The system includes specialized handling for different device architectures:

```mermaid
flowchart LR
    subgraph "Architecture Detection"
        A["main.cpp<br>preSpecialize()"] --> B{"Architecture?"}
        B -->|"ARM/AArch64"| C["Native execution"]
        B -->|"x86/x86_64"| D["Load ARM library<br>for NativeBridge"]
    end
    
    subgraph "NativeBridge Handling"
        D --> E["hack.cpp<br>NativeBridgeLoad()"]
        E --> F["Load libhoudini.so<br>or other bridge"]
        F --> G["Execute ARM code<br>on x86 device"]
    end
```

Key implementation details:
- On ARM devices, the code runs natively
- On x86 devices, the module:
  1. Loads ARM binary from the module package
  2. Uses NativeBridge (typically Houdini) to execute ARM code
  3. Falls back to native execution if NativeBridge fails

Sources: [module/src/main/cpp/main.cpp:48-77](), [module/src/main/cpp/hack.cpp:114-187]()

## Memory Organization

The system interacts with several key memory regions:

| Memory Region | Description | Purpose |
|---------------|-------------|---------|
| Module Memory | Zygisk module loaded at app startup | Contains the module code |
| Game Process Memory | Target Unity game memory space | Contains IL2CPP runtime and game code |
| libil2cpp.so | IL2CPP runtime library mapped in game process | Contains IL2CPP API functions |
| IL2CPP Metadata | In-memory structures describing IL2CPP types | Source of extracted type information |

Sources: [module/src/main/cpp/il2cpp_dump.cpp:26-39](), [module/src/main/cpp/hack.cpp:20-36]()

## Error Handling

The system implements several error handling mechanisms:

1. **IL2CPP Library Loading**: Attempts to load libil2cpp.so for up to 10 seconds with retries
2. **IL2CPP API Function Resolution**: Logs warnings when API functions aren't found
3. **NativeBridge Loading**: Falls back to native execution if NativeBridge fails
4. **Version Compatibility**: Supports both newer (2018.3+) and older IL2CPP versions with different extraction methods

Sources: [module/src/main/cpp/hack.cpp:20-36](), [module/src/main/cpp/il2cpp_dump.cpp:28-39](), [module/src/main/cpp/il2cpp_dump.cpp:357-418]()

## Integration with Unity IL2CPP Runtime

The IL2CPP dumper integrates with Unity's IL2CPP runtime through dynamically resolved function pointers:

```mermaid
classDiagram
    class "IL2CPP API Functions" {
        +il2cpp_domain_get()
        +il2cpp_thread_attach()
        +il2cpp_domain_get_assemblies()
        +il2cpp_assembly_get_image()
        +il2cpp_image_get_class_count()
        +il2cpp_image_get_class()
        +il2cpp_class_get_type()
        +il2cpp_class_get_name()
        +il2cpp_class_get_namespace()
        +il2cpp_type_get_name()
        +Many other functions...
    }
    
    class "IL2CPP Dumper" {
        +il2cpp_api_init()
        +il2cpp_dump()
        -dump_type()
        -dump_field()
        -dump_property()
        -dump_method()
    }
    
    "IL2CPP API Functions" <-- "IL2CPP Dumper" : Uses
```

The integration works by:
1. Dynamically loading the libil2cpp.so library
2. Resolving IL2CPP API function pointers using `xdl_sym`
3. Using these function pointers to navigate the IL2CPP type system
4. Extracting metadata about classes, methods, fields, and properties

Sources: [module/src/main/cpp/il2cpp_dump.cpp:28-39](), [module/src/main/cpp/il2cpp_dump.cpp:325-344]()

## Summary

The Zygisk-Il2CppDumper architecture provides a flexible and robust system for extracting IL2CPP metadata from Unity games at runtime. The architecture's modular design separates concerns between Zygisk integration, architecture-specific handling, and IL2CPP metadata extraction, allowing each component to focus on its specific responsibilities.

The system successfully addresses several technical challenges:
1. Injecting into the target game process using Zygisk
2. Supporting multiple device architectures through NativeBridge integration
3. Extracting IL2CPP metadata despite protection, encryption, or obfuscation
4. Supporting different versions of Unity's IL2CPP runtime
5. Generating usable C# code representing the extracted metadata

This architecture enables the system to bypass various protection mechanisms by operating directly on the IL2CPP runtime in memory, rather than attempting to decompile or decrypt game files.

---

# Page: Il2Cpp Dumping System

# Il2Cpp Dumping System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [module/src/main/cpp/il2cpp_dump.cpp](module/src/main/cpp/il2cpp_dump.cpp)
- [module/src/main/cpp/il2cpp_dump.h](module/src/main/cpp/il2cpp_dump.h)

</details>



The Il2Cpp Dumping System is the core component of Zygisk-Il2CppDumper responsible for extracting metadata from IL2CPP-based Unity games. This subsystem interfaces with the IL2CPP runtime to extract detailed type information (classes, fields, methods, properties) and generates a C# representation stored in a dump.cs file. For information about how this system is integrated with Zygisk, see [Zygisk Module Implementation](#3).

## System Architecture

### Il2Cpp Dumping Workflow

```mermaid
flowchart TD
    A["il2cpp_api_init"] --> B["Wait for IL2CPP initialization"]
    B --> C["il2cpp_dump"]
    C --> D["Get assemblies from domain"]
    D --> E{"IL2CPP version check"}
    E -- ">= 2018.3" --> F["Direct class access"]
    E -- "< 2018.3" --> G["Reflection-based access"]
    F --> H["Extract metadata"]
    G --> H
    H --> I["Generate C# representation"]
    I --> J["Write to dump.cs"]
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:325-344](), [module/src/main/cpp/il2cpp_dump.cpp:346-429]()

### Component Relationships

```mermaid
classDiagram
    class "il2cpp_api_init()" {
        Initialize IL2CPP API functions
        Calculate IL2CPP base address
        Wait for VM initialization
    }
    class "il2cpp_dump()" {
        Extract metadata from IL2CPP
        Generate C# output
        Write to dump.cs file
    }
    class "dump_type()" {
        Extract class/struct/enum info
        Handle inheritance
        Generate type declarations
    }
    class "dump_field()" {
        Extract field metadata
        Handle access modifiers
        Generate field declarations
    }
    class "dump_property()" {
        Extract property metadata
        Handle get/set accessors
        Generate property declarations
    }
    class "dump_method()" {
        Extract method metadata
        Handle parameters
        Generate method declarations
    }
    
    "il2cpp_api_init()" --> "il2cpp_dump()" : enables
    "il2cpp_dump()" --> "dump_type()" : calls
    "dump_type()" --> "dump_field()" : calls
    "dump_type()" --> "dump_property()" : calls
    "dump_type()" --> "dump_method()" : calls
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:249-323](), [module/src/main/cpp/il2cpp_dump.cpp:197-247](), [module/src/main/cpp/il2cpp_dump.cpp:158-195](), [module/src/main/cpp/il2cpp_dump.cpp:95-156]()

## IL2CPP API Initialization

The system first initializes the IL2CPP API by loading function pointers from the Unity game's libil2cpp.so library. This is performed by the `il2cpp_api_init` function which:

1. Loads all IL2CPP API functions using the `xdl_sym` function
2. Calculates the IL2CPP base address for computing relative addresses
3. Waits until the IL2CPP VM is initialized
4. Attaches to the IL2CPP thread

```
void il2cpp_api_init(void *handle) {
    // Initialize the IL2CPP API
    // Calculate base address
    // Wait for VM initialization
    // Attach to IL2CPP thread
}
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:325-344]()

## Metadata Extraction Process

The metadata extraction is performed by the `il2cpp_dump` function, which orchestrates the entire extraction process:

### Version-Specific Handling

```mermaid
flowchart TD
    A["il2cpp_dump()"] --> B{"il2cpp_image_get_class exists?"}
    B -- "Yes" --> C["Version >= 2018.3"]
    C --> D["Direct class iteration"]
    B -- "No" --> E["Version < 2018.3"]
    E --> F["Reflection-based iteration"]
    D --> G["Process classes"]
    F --> G
    G --> H["Write dump.cs"]
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:346-429]()

The system handles different IL2CPP versions differently:

| Version | Method | Implementation Details |
|---------|--------|------------------------|
| >= 2018.3 | Direct class access | Uses `il2cpp_image_get_class` to iterate through classes directly |
| < 2018.3 | Reflection-based | Uses System.Reflection to load assemblies and access types |

Sources: [module/src/main/cpp/il2cpp_dump.cpp:357-372](), [module/src/main/cpp/il2cpp_dump.cpp:373-418]()

### Type Information Extraction

The `dump_type` function extracts information about a type (class, struct, enum, or interface):

1. Extracts namespace information
2. Determines type modifiers (public, private, abstract, sealed, etc.)
3. Identifies the type kind (class, struct, enum, interface)
4. Extracts inheritance information (base class and implemented interfaces)
5. Calls `dump_field`, `dump_property`, and `dump_method` to extract member information

```
std::string dump_type(const Il2CppType *type) {
    // Extract namespace
    // Extract type attributes and modifiers
    // Determine inheritance
    // Call dump_field, dump_property, dump_method
}
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:249-323]()

### Field Extraction

The `dump_field` function extracts information about fields:

1. Determines field modifiers (public, private, static, readonly, etc.)
2. Extracts field type and name
3. Handles enum constants by extracting their values
4. Records field offset information

```mermaid
flowchart TD
    A["dump_field(klass)"] --> B["Get field iterator"]
    B --> C["For each field"]
    C --> D["Extract field flags"]
    D --> E["Determine access modifiers"]
    E --> F["Extract field type"]
    F --> G["Extract field name"]
    G --> H{"Is enum constant?"}
    H -- "Yes" --> I["Extract constant value"]
    H -- "No" --> J["Record field offset"]
    I --> K["Format field declaration"]
    J --> K
    K --> C
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:197-247]()

### Property Extraction

The `dump_property` function extracts information about properties:

1. Gets getter and setter methods
2. Determines property type from the getter/setter
3. Extracts property name
4. Records getter and setter accessibility

Sources: [module/src/main/cpp/il2cpp_dump.cpp:158-195]()

### Method Extraction

The `dump_method` function extracts information about methods:

1. Determines method modifiers (public, private, virtual, abstract, etc.)
2. Extracts return type and method name
3. Records method address information (RVA and VA)
4. Extracts parameter information (name, type, ref/out/in modifiers)

Sources: [module/src/main/cpp/il2cpp_dump.cpp:95-156]()

## Output Format

The system generates a C# representation of the IL2CPP metadata in the following format:

```csharp
// Namespace: ExampleNamespace
public class ExampleClass : BaseClass, IExampleInterface
{
    // Fields
    public int exampleField; // 0x10
    private static readonly string staticField; // 0x0

    // Properties
    public string ExampleProperty { get; set; }
    
    // Methods
    // RVA: 0x12345 VA: 0x7FFFF12345
    public virtual void ExampleMethod(int param1, ref string param2) { }
}
```

The dump.cs file contains several sections:

| Section | Description |
|---------|-------------|
| Image list | List of all assemblies in the IL2CPP application |
| Type declarations | Class, struct, enum, and interface definitions |
| Field declarations | Field definitions with modifiers, types, and memory offsets |
| Property declarations | Property definitions with accessors |
| Method declarations | Method definitions with parameters and memory addresses |

Sources: [module/src/main/cpp/il2cpp_dump.cpp:419-428]()

## Implementation Details

### API Function Loading

The system uses a macro-based approach to load IL2CPP API functions dynamically:

```cpp
#define DO_API(r, n, p) {                      \
    n = (r (*) p)xdl_sym(handle, #n, nullptr); \
    if(!n) {                                   \
        LOGW("api not found %s", #n);          \
    }                                          \
}
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:28-38]()

### Base Address Calculation

To calculate relative addresses for methods (RVA), the system determines the IL2CPP base address:

```cpp
Dl_info dlInfo;
if (dladdr((void *) il2cpp_domain_get_assemblies, &dlInfo)) {
    il2cpp_base = reinterpret_cast<uint64_t>(dlInfo.dli_fbase);
}
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:329-333]()

### Method Modifier Extraction

The system extracts method modifiers using bitmasking operations:

```cpp
std::string get_method_modifier(uint32_t flags) {
    std::stringstream outPut;
    auto access = flags & METHOD_ATTRIBUTE_MEMBER_ACCESS_MASK;
    // Extract access modifiers
    // Extract virtual/abstract/override modifiers
    // Extract other modifiers
    return outPut.str();
}
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:41-85]()

## Integration with Other Components

The Il2Cpp Dumping System is used by the [Architecture Handling](#4) component, which calls `il2cpp_api_init` and `il2cpp_dump` after the target application has been detected and libil2cpp.so has been loaded.

```mermaid
sequenceDiagram
    participant ZM as "Zygisk Module"
    participant AH as "Architecture Handler"
    participant DS as "Il2Cpp Dumping System"
    participant IL as "IL2CPP Runtime"
    
    ZM->>AH: Detect target application
    AH->>AH: Load libil2cpp.so
    AH->>DS: il2cpp_api_init(handle)
    DS->>IL: Load API functions
    DS->>IL: Wait for VM initialization
    AH->>DS: il2cpp_dump(outDir)
    DS->>IL: Extract metadata
    DS->>ZM: Write dump.cs to output directory
```

Sources: [module/src/main/cpp/il2cpp_dump.h:8-10]()

The Il2Cpp Dumping System provides a powerful mechanism for extracting detailed metadata from IL2CPP-based Unity games, enabling further analysis and reverse engineering of Unity applications.

---

# Page: Metadata Extraction Process

# Metadata Extraction Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [module/src/main/cpp/il2cpp_dump.cpp](module/src/main/cpp/il2cpp_dump.cpp)

</details>



The Metadata Extraction Process is the core functionality of Zygisk-Il2CppDumper, responsible for extracting class information, methods, fields, and properties from IL2CPP-based Unity games. This process transforms internal IL2CPP metadata into a human-readable C# representation saved as a dump.cs file, which is valuable for understanding and analyzing the target game's code structure.

## IL2CPP API Initialization

Before extracting metadata, the system must initialize access to the IL2CPP runtime API functions.

Title: IL2CPP API Initialization Process

```mermaid
sequenceDiagram
    participant "ZygiskModule" as Module
    participant "IL2CPP Runtime" as Runtime
    participant "IL2CPP VM" as VM
    participant "IL2CPP Domain" as Domain
    
    Module->>Runtime: "il2cpp_api_init(handle)"
    Module->>Runtime: "init_il2cpp_api(handle)"
    Note over Module,Runtime: "Initialize function pointers using xdl_sym"
    
    Module->>Runtime: "Calculate il2cpp_base address via dladdr"
    
    loop "Until VM is initialized"
        Module->>VM: "il2cpp_is_vm_thread(nullptr)"
        VM-->>Module: "Not ready"
        Note over Module: "Sleep 1 second"
    end
    
    VM-->>Module: "Ready"
    Module->>Domain: "il2cpp_domain_get()"
    Domain-->>Module: "domain"
    Module->>VM: "il2cpp_thread_attach(domain)"
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:325-344]()

The API initialization occurs in `il2cpp_api_init()` which performs these key steps:
- Loads function pointers for all IL2CPP API functions using the `DO_API` macro
- Calculates the base address of the libil2cpp.so library (stored in `il2cpp_base`)
- Waits for the IL2CPP VM thread to be ready
- Attaches the current thread to the IL2CPP domain

## Main Extraction Workflow

The metadata extraction is coordinated by the `il2cpp_dump()` function, which orchestrates the process from IL2CPP runtime introspection to file output.

Title: Metadata Extraction Workflow

```mermaid
flowchart TD
    A["il2cpp_dump(outDir)"] --> B["Get domain and assemblies"]
    B --> C{"Check IL2CPP version via presence of il2cpp_image_get_class"}
    
    C -->|"≥ 2018.3"| D["Direct class access path"]
    C -->|"< 2018.3"| E["Reflection-based path"]
    
    D --> F["For each image"]
    F --> G["Get class count"]
    G --> H["For each class"]
    H --> I["il2cpp_image_get_class(image, index)"]
    
    E --> J["Load corlib"]
    J --> K["Get System.Reflection.Assembly class"]
    K --> L["Get Assembly.Load and GetTypes methods"]
    L --> M["For each image"]
    M --> N["Load assembly by name"]
    N --> O["GetTypes()"]
    O --> P["For each type"]
    P --> Q["il2cpp_class_from_system_type()"]
    
    I --> R["dump_type()"]
    Q --> R
    
    R --> S["Generate C# code"]
    S --> T["Write to dump.cs in outDir/files/"]
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:346-429]()

The main extraction function handles:
1. Obtaining the IL2CPP domain and all loaded assemblies
2. Selecting the appropriate extraction method based on IL2CPP version
3. Iterating through all classes in all assemblies
4. Extracting metadata for each class
5. Writing the extracted data to a dump.cs file

## Type Extraction Hierarchy

The type extraction process is hierarchical, with multiple functions working together to extract different aspects of type metadata.

Title: Type Extraction Function Relationships

```mermaid
classDiagram
    class "il2cpp_dump" {
        +Extract from all assemblies
        +Handle version differences
        +Write output file
    }
    
    class "dump_type" {
        +Extract class metadata
        +Handle inheritance
        +Extract modifiers
        +Coordinate other extractors
    }
    
    class "dump_field" {
        +Extract field metadata
        +Handle field modifiers
        +Extract field type and value
    }
    
    class "dump_property" {
        +Extract property metadata
        +Handle getters and setters
        +Determine property type
    }
    
    class "dump_method" {
        +Extract method metadata
        +Handle method modifiers
        +Extract parameters
        +Calculate method addresses
    }
    
    "il2cpp_dump" --> "dump_type" : calls
    "dump_type" --> "dump_field" : calls
    "dump_type" --> "dump_property" : calls
    "dump_type" --> "dump_method" : calls
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:95-323]()

## Type Extraction Details

The `dump_type()` function extracts metadata for a single class or type:

```mermaid
flowchart TD
    A["dump_type(type)"] --> B["Get class from type"]
    B --> C["Extract namespace"]
    C --> D["Extract class attributes"]
    D --> E["Determine class kind (class/struct/enum/interface)"]
    E --> F["Extract parent class and interfaces"]
    F --> G["Generate class declaration"]
    G --> H["Call dump_field()"]
    G --> I["Call dump_property()"]
    G --> J["Call dump_method()"]
    H & I & J --> K["Generate complete C# representation"]
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:249-323]()

The type extraction process:
1. Obtains the class from the IL2CPP type
2. Extracts the namespace and attributes (e.g., `[Serializable]`)
3. Determines class modifiers (public, abstract, sealed, etc.)
4. Determines the kind of type (class, struct, enum, interface)
5. Extracts inheritance information (base class and interfaces)
6. Generates C# code for the class declaration
7. Calls other functions to extract fields, properties, and methods

## Field Extraction

The `dump_field()` function extracts all fields from a class:

| Extracted Information | IL2CPP API Used |
|-----------------------|-----------------|
| Access modifiers | `il2cpp_field_get_flags()` |
| Field type | `il2cpp_field_get_type()` |
| Field name | `il2cpp_field_get_name()` |
| Field offset | `il2cpp_field_get_offset()` |
| Enum values | `il2cpp_field_static_get_value()` |

Sources: [module/src/main/cpp/il2cpp_dump.cpp:197-247]()

The field extraction generates C# field declarations with appropriate modifiers such as `public`, `private`, `static`, `readonly`, and `const`.

## Property Extraction

The `dump_property()` function extracts all properties from a class:

```mermaid
flowchart TD
    A["dump_property(klass)"] --> B["Iterate through properties"]
    B --> C["Get getter and setter methods"]
    C --> D{"Has getter?"}
    D -->|"Yes"| E["Get property type from getter return type"]
    D -->|"No"| F{"Has setter?"}
    F -->|"Yes"| G["Get property type from setter parameter"]
    F -->|"No"| H["Unknown property type"]
    E & G --> I["Extract property modifiers from method flags"]
    I --> J["Generate C# property declaration with accessors"]
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:158-195]()

Properties are extracted by examining their getter and setter methods to determine:
- Property type
- Access modifiers
- Getter/setter availability

## Method Extraction

The `dump_method()` function extracts all methods from a class:

| Extracted Information | IL2CPP API Used |
|-----------------------|-----------------|
| Method address | `method->methodPointer` |
| Method flags | `il2cpp_method_get_flags()` |
| Return type | `il2cpp_method_get_return_type()` |
| Method name | `il2cpp_method_get_name()` |
| Parameter count | `il2cpp_method_get_param_count()` |
| Parameter types | `il2cpp_method_get_param()` |
| Parameter names | `il2cpp_method_get_param_name()` |

Sources: [module/src/main/cpp/il2cpp_dump.cpp:95-156]()

Method extraction produces detailed C# method signatures including:
- Method modifiers (public, private, static, virtual, override, etc.)
- Return type
- Method name
- Parameters with types and modifiers (ref, out, in)
- Memory addresses (RVA, VA) for debugging

## Version Compatibility

The system supports different IL2CPP versions through version-specific extraction paths:

| IL2CPP Version | Detection Method | Extraction Approach |
|----------------|------------------|---------------------|
| >= 2018.3 | `il2cpp_image_get_class` exists | Direct class access via `il2cpp_image_get_class()` |
| < 2018.3 | `il2cpp_image_get_class` missing | Reflection-based using System.Reflection.Assembly |

Sources: [module/src/main/cpp/il2cpp_dump.cpp:357-418]()

For older versions, the system:
1. Loads the System.Reflection.Assembly class from corlib
2. Gets the Assembly.Load and Assembly.GetTypes methods
3. Uses reflection to load each assembly and get its types
4. Converts reflection types to IL2CPP classes

## Output Generation

The final step converts all extracted metadata into a single C# file:

```mermaid
flowchart LR
    A["Extracted metadata"] --> B["Combine all image data"]
    B --> C["Format as C# code"]
    C --> D["Write to outDir/files/dump.cs"]
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:419-428]()

The output file contains:
- A header listing all images (assemblies) in the application
- Complete C# declarations for all classes, organized by assembly
- Fields, properties, and methods with appropriate modifiers and types
- Memory addresses (RVA, VA) for methods to aid in further analysis

This metadata extraction process provides a comprehensive view of the target application's code structure, enabling reverse engineering and analysis of IL2CPP-based Unity games.

---

# Page: API Functions

# API Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [module/src/main/cpp/il2cpp_dump.cpp](module/src/main/cpp/il2cpp_dump.cpp)
- [module/src/main/cpp/il2cpp_dump.h](module/src/main/cpp/il2cpp_dump.h)

</details>



This document details the key functions that make up the Il2Cpp dumping API in the Zygisk-Il2CppDumper system. The API provides mechanisms for initializing Il2Cpp interfaces, extracting metadata from Unity games, and formatting this data into readable C# code. For information about how the metadata extraction process works, see [Metadata Extraction Process](#2.1).

## Core API Functions

The Il2Cpp dumping system exposes two primary API functions that drive the metadata extraction process:

| Function | Description |
|----------|-------------|
| `il2cpp_api_init(void *handle)` | Initializes the Il2Cpp API by loading function pointers |
| `il2cpp_dump(const char *outDir)` | Extracts metadata from Il2Cpp runtime and writes to a file |

### Il2Cpp API Initialization Flow

```mermaid
flowchart TD
    INIT["il2cpp_api_init(handle)"] --> LOAD["init_il2cpp_api(handle)"]
    LOAD --> API["DO_API macro to load IL2CPP functions"]
    INIT --> BASE["dladdr to compute IL2CPP base"]
    INIT --> WAIT["while loop for il2cpp_is_vm_thread"]
    INIT --> ATTACH["il2cpp_thread_attach to domain"]
```

The `il2cpp_api_init` function:
1. Takes a handle to the loaded `libil2cpp.so` library
2. Calls `init_il2cpp_api` to dynamically load Il2Cpp functions
3. Computes the base address of the Il2Cpp library using `dladdr`
4. Waits for the Il2Cpp virtual machine to initialize
5. Attaches the current thread to the Il2Cpp domain

Sources: [module/src/main/cpp/il2cpp_dump.cpp:325-344](), [module/src/main/cpp/il2cpp_dump.cpp:28-39]()

### Il2Cpp Dumping Flow

```mermaid
flowchart TD
    DUMP["il2cpp_dump(outDir)"] --> GET["il2cpp_domain_get & il2cpp_domain_get_assemblies"]
    GET --> CHECK{"il2cpp_image_get_class check"}
    CHECK -->|"Present"| DIRECT["il2cpp_image_get_class iteration"]
    CHECK -->|"Missing"| REFLECT["Assembly.Load & GetTypes reflection"]
    DIRECT & REFLECT --> TYPE["dump_type for each class"]
    TYPE --> OUT["ofstream to dump.cs"]
```

The `il2cpp_dump` function:
1. Gets the current Il2Cpp domain and assemblies
2. Checks if `il2cpp_image_get_class` is available (Unity 2018.3+)
   - If available, uses direct class access
   - If unavailable, uses reflection to access types
3. For each class, calls `dump_type` to extract metadata
4. Writes all extracted data to a file named `dump.cs` in the specified directory

Sources: [module/src/main/cpp/il2cpp_dump.cpp:346-429]()

## Metadata Extraction Functions

The API includes several helper functions that extract and format different types of metadata:

| Function | Description |
|----------|-------------|
| `dump_type(const Il2CppType *type)` | Extracts class/struct/enum/interface information |
| `dump_field(Il2CppClass *klass)` | Extracts field information |
| `dump_property(Il2CppClass *klass)` | Extracts property information |
| `dump_method(Il2CppClass *klass)` | Extracts method information |

### Metadata Extraction Process

```mermaid
flowchart LR
    TYPE["dump_type(type)"] --> INFO["il2cpp_class_get_namespace & flags"]
    TYPE --> FIELD["dump_field(klass)"]
    TYPE --> PROP["dump_property(klass)"]
    TYPE --> METHOD["dump_method(klass)"]
    FIELD --> F_INFO["il2cpp_field_get_flags & il2cpp_field_get_type"]
    PROP --> P_INFO["il2cpp_property_get_get_method & il2cpp_property_get_set_method"]
    METHOD --> M_INFO["il2cpp_method_get_flags & il2cpp_method_get_return_type"]
    F_INFO & P_INFO & M_INFO --> FORMAT["stringstream to format C# syntax"]
    FORMAT --> RETURN["return string"]
```

This diagram shows how metadata is extracted and processed, with each specialized function handling a specific aspect of the class structure.

Sources: [module/src/main/cpp/il2cpp_dump.cpp:249-323](), [module/src/main/cpp/il2cpp_dump.cpp:197-247](), [module/src/main/cpp/il2cpp_dump.cpp:158-195](), [module/src/main/cpp/il2cpp_dump.cpp:95-156]()

## Helper Functions

The API also includes utility functions that assist in the metadata extraction process:

| Function | Description |
|----------|-------------|
| `get_method_modifier(uint32_t flags)` | Determines method modifiers based on flags |
| `_il2cpp_type_is_byref(const Il2CppType *type)` | Checks if a type is passed by reference |

### Function Call Hierarchy

```mermaid
classDiagram
    class il2cpp_api_init {
        +init_il2cpp_api()
        +dladdr for il2cpp_base
        +il2cpp_is_vm_thread wait loop
        +il2cpp_thread_attach()
    }
    
    class il2cpp_dump {
        +il2cpp_domain_get()
        +il2cpp_domain_get_assemblies()
        +il2cpp_image_get_class or reflection
        +ofstream to dump.cs
    }
    
    class dump_type {
        +il2cpp_class_from_type()
        +il2cpp_class_get_namespace()
        +il2cpp_class_get_flags()
        +stringstream for C# code
    }
    
    il2cpp_api_init --> init_il2cpp_api : calls
    il2cpp_dump --> dump_type : calls
    dump_type --> dump_field : calls
    dump_type --> dump_property : calls
    dump_type --> dump_method : calls
    dump_method --> get_method_modifier : calls
    dump_method --> _il2cpp_type_is_byref : calls
```

This diagram illustrates the relationships between the various API functions, showing the call hierarchy during the dumping process.

Sources: [module/src/main/cpp/il2cpp_dump.cpp:41-85](), [module/src/main/cpp/il2cpp_dump.cpp:87-93]()

## Type Information Details

The type extraction functionality processes various C# language constructs:

| Type | Handled By |
|------|------------|
| Classes | `dump_type` checks flags for abstract, sealed, static |
| Enums | `dump_type` and `dump_field` extract enum values |
| Structs | `dump_type` identifies value types |
| Interfaces | `dump_type` extracts interface definitions |
| Inheritance | `dump_type` extracts parent class and implemented interfaces |

### Field Information Extraction

The `dump_field` function extracts field-related metadata including:

- Access modifiers (public, private, protected, internal)
- Special modifiers (static, readonly, const)
- Field type and name
- Memory offset information
- For enum fields, their constant values

Sources: [module/src/main/cpp/il2cpp_dump.cpp:197-247]()

### Property Information Extraction

The `dump_property` function extracts property-related metadata including:

- Access modifiers inherited from get/set methods
- Property type and name
- Available accessors (get, set, or both)

Sources: [module/src/main/cpp/il2cpp_dump.cpp:158-195]()

### Method Information Extraction

The `dump_method` function extracts method-related metadata including:

- Access modifiers (public, private, protected, internal)
- Special modifiers (static, virtual, override, abstract, sealed)
- Return type and name
- Parameters with types and modifiers (ref, out, in)
- Memory address information (RVA and VA)

Sources: [module/src/main/cpp/il2cpp_dump.cpp:95-156](), [module/src/main/cpp/il2cpp_dump.cpp:41-85]()

## Output Format

The API generates a C#-formatted representation of all extracted metadata, structured as follows:

```
// Image X: [assembly name]

// Namespace: [namespace]
[accessibility] [modifiers] [type] [name] [: base classes/interfaces]
{
    // Fields
    [accessibility] [modifiers] [type] [name]; // [offset]

    // Properties
    [accessibility] [modifiers] [type] [name] { get; set; }

    // Methods
    // RVA: [relative address] VA: [virtual address]
    [accessibility] [modifiers] [return type] [name]([parameters]) { }
}
```

This structured output provides a comprehensive view of the IL2CPP-based application's internal class hierarchy and structures, enabling further analysis and reverse engineering.

Sources: [module/src/main/cpp/il2cpp_dump.cpp:419-429]()

---

# Page: Version Compatibility

# Version Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [module/src/main/cpp/il2cpp_dump.cpp](module/src/main/cpp/il2cpp_dump.cpp)

</details>



This document explains how Zygisk-Il2CppDumper handles different versions of Unity's IL2CPP runtime to ensure broad compatibility across various Unity games. The project includes specific mechanisms to detect and adapt to changes in the IL2CPP API structure across Unity versions, particularly focusing on the significant changes introduced in Unity 2018.3.

For information about building the module for different Unity games, see [Customizing the Target Game](#5.3).

## Version Detection Mechanism

Zygisk-Il2CppDumper employs a feature detection approach rather than explicit version checking to determine the IL2CPP runtime version. This technique makes the tool more resilient to changes in the IL2CPP API.

```mermaid
flowchart TD
    A["il2cpp_dump() function"] --> B{"Check for il2cpp_image_get_class function"}
    B -->|"Present (Unity 2018.3+)"| C["Use direct class access approach"]
    B -->|"Absent (Pre-Unity 2018.3)"| D["Use reflection-based approach"]
    C --> E["Process using il2cpp_image_get_class"]
    D --> F["Process using Assembly.Load and Assembly.GetTypes"]
    E & F --> G["Generate dump.cs output"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
```

**Feature Detection Logic:**

The system checks for the availability of the `il2cpp_image_get_class` function. This function was introduced in Unity 2018.3, making it an effective marker for differentiating between older and newer IL2CPP versions.

Sources: [module/src/main/cpp/il2cpp_dump.cpp:357-373]()

## Handling Unity 2018.3+ Versions

For Unity versions 2018.3 and later, the dumper uses a direct approach to access class metadata.

```mermaid
sequenceDiagram
    participant "il2cpp_dump" as Dumper
    participant "il2cpp_domain_get_assemblies" as DomainAPI
    participant "il2cpp_image_get_class_count" as ImageCountAPI
    participant "il2cpp_image_get_class" as ImageClassAPI
    participant "dump_type" as TypeDumper
    
    Dumper->>DomainAPI: Get all assemblies
    loop For each assembly
        Dumper->>DomainAPI: Get image
        Dumper->>ImageCountAPI: Get class count
        loop For each class
            Dumper->>ImageClassAPI: Get class at index
            Dumper->>TypeDumper: Dump class type information
        end
    end
```

**Modern Approach (2018.3+):**
1. The system retrieves all assemblies using `il2cpp_domain_get_assemblies`
2. For each assembly, it gets the corresponding image
3. It then accesses class information directly through:
   - `il2cpp_image_get_class_count` to determine the number of classes
   - `il2cpp_image_get_class` to access each class by index
4. Each class's metadata is extracted and written to the output file

Sources: [module/src/main/cpp/il2cpp_dump.cpp:359-372]()

## Handling Pre-Unity 2018.3 Versions

For older Unity versions (before 2018.3), the dumper uses a reflection-based approach.

```mermaid
flowchart TD
    A["Pre-2018.3 Processing"] --> B["Get corlib reference"]
    B --> C["Locate System.Reflection.Assembly class"]
    C --> D["Get Assembly.Load method pointer"]
    C --> E["Get Assembly.GetTypes method pointer"]
    
    subgraph "For each assembly"
        F["Get image name"] --> G["Strip file extension"]
        G --> H["Create IL2CPP string from name"]
        H --> I["Call Assembly.Load"]
        I --> J["Call Assembly.GetTypes"]
        J --> K["Process each type using il2cpp_class_from_system_type"]
        K --> L["Dump type information"]
    end
    
    E --> F
    D --> I
```

**Legacy Approach (Pre-2018.3):**
1. The system obtains a reference to the corlib
2. It locates the `System.Reflection.Assembly` class
3. It retrieves method pointers for:
   - `Assembly.Load` to load assemblies by name
   - `Assembly.GetTypes` to get all types in an assembly
4. For each assembly:
   - The system loads it using reflection
   - Gets all types using the `GetTypes` method
   - Converts each reflection type to an IL2CPP class using `il2cpp_class_from_system_type`
   - Extracts and dumps the class metadata

Sources: [module/src/main/cpp/il2cpp_dump.cpp:373-417]()

## Version-Specific API Usage

The table below outlines the key API differences between Unity versions:

| Feature | Unity < 2018.3 | Unity ≥ 2018.3 |
|---------|----------------|----------------|
| Class Enumeration | Uses reflection (`Assembly.GetTypes`) | Direct (`il2cpp_image_get_class`) |
| Type Access | `il2cpp_class_from_system_type` | `il2cpp_class_get_type` |
| Code Path | Reflection-based | Direct class access |
| Log Message | "Version less than 2018.3" | "Version greater than 2018.3" |

Sources: [module/src/main/cpp/il2cpp_dump.cpp:357-373]()

## Why Different Approaches Are Required

Unity 2018.3 introduced significant changes to the IL2CPP runtime, including new API functions that provide more direct access to type information. The version detection and dual-path approach is necessary because:

1. **API Evolution**: The IL2CPP API has evolved over time, with newer versions providing more efficient methods for accessing class metadata
2. **Internal Structure Changes**: The internal structure of IL2CPP metadata has changed between versions
3. **Reflection Fallback**: For older Unity games, reflection provides a reliable method to access metadata when direct methods aren't available

```mermaid
graph TD
    subgraph "API Evolution Timeline"
        A["Pre-2018.3 IL2CPP"] -->|"Added direct class access"| B["Unity 2018.3 IL2CPP"]
        B -->|"Further API refinements"| C["Modern IL2CPP"]
    end
    
    subgraph "IL2CPP Dumper Strategies"
        D["Version Detection"] -->|"< 2018.3"| E["Reflection-based dumping"]
        D -->|"≥ 2018.3"| F["Direct API-based dumping"]
    end
    
    A -.->|"Compatible with"| E
    B -.->|"Compatible with"| F
    C -.->|"Compatible with"| F
```

By implementing these different approaches, Zygisk-Il2CppDumper maintains compatibility with a wide range of Unity games using different IL2CPP versions, from older titles to the most recent releases.

Sources: [module/src/main/cpp/il2cpp_dump.cpp:346-429]()

## Integration with Overall Dumping Process

The version compatibility handling is integrated into the broader dumping process, which follows this general flow:

1. Initialize IL2CPP API functions
2. Wait for IL2CPP initialization to complete
3. Detect IL2CPP version based on available functions
4. Select appropriate dumping strategy
5. Extract metadata using version-specific approach
6. Generate unified C# output regardless of source version

This design ensures that regardless of the Unity version, the dumper produces consistent output files that can be used for further analysis.

Sources: [module/src/main/cpp/il2cpp_dump.cpp:325-429]()

---

# Page: Zygisk Module Implementation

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

# Page: Target Application Detection

# Target Application Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [module/src/main/cpp/game.h](module/src/main/cpp/game.h)
- [module/src/main/cpp/main.cpp](module/src/main/cpp/main.cpp)

</details>



This document explains how Zygisk-Il2CppDumper identifies and targets specific Unity applications for IL2CPP metadata extraction. It covers the configuration, detection process, and preparation for code injection. For information about the module lifecycle after detection, see [Module Lifecycle](#3.2).

## Target Definition

The module is designed to target a specific Unity game or application defined in the configuration. This targeting ensures that the dumping operations only affect the intended application and not other processes on the device.

```mermaid
flowchart LR
    A["game.h"] -->|"Defines"| B["GamePackageName"]
    B -->|"Used by"| C["MyModule::preSpecialize()"]
    C -->|"Compares with"| D["App package name"]
    D -->|"If match"| E["Enable dumping"]
    D -->|"If no match"| F["Disable module"]
```

The target application is defined in a simple macro in the `game.h` file:

```cpp
#define GamePackageName "com.game.packagename"
```

To customize the module for a different target, you need to modify this package name to match your desired application.

Sources: [module/src/main/cpp/game.h:8-8]()

## Detection Process

When any Android application starts, the Zygote process creates a new process for it. Zygisk allows modules to hook into this process creation, giving an opportunity to identify and inject code into specific applications.

```mermaid
sequenceDiagram
    participant Z as "Zygote Process"
    participant M as "MyModule"
    participant T as "Target App Process"
    
    Z->>M: "preAppSpecialize()"
    M->>M: "Extract package_name"
    M->>M: "Check against GamePackageName"
    
    alt Package name matches
        M->>M: "Set enable_hack = true"
        M->>M: "Save app_data_dir"
        M->>M: "Prepare architecture specific data"
        M-->>Z: "Return control"
        Z->>T: "Create app process"
        Z->>M: "postAppSpecialize()"
        M->>T: "Launch hack_thread (detached)"
    else Package name doesn't match
        M->>M: "Set DLCLOSE_MODULE_LIBRARY option"
        M-->>Z: "Return control"
        Z->>T: "Create app process (no injection)"
    end
```

The detection process works as follows:

1. When an app is about to be launched, Zygisk calls the module's `preAppSpecialize` method
2. The module extracts the package name from the specialization arguments
3. The package name is compared with the target defined in `GamePackageName`
4. If it matches, the module:
   - Sets a flag to enable the hack
   - Saves the application's data directory path
   - Performs architecture-specific preparations
5. If it doesn't match, the module requests to be unloaded from memory to reduce overhead

After the process specialization completes, the `postAppSpecialize` method is called, and if the target was detected, a detached thread is started to begin the dumping process.

Sources: [module/src/main/cpp/main.cpp:25-31](), [module/src/main/cpp/main.cpp:48-50](), [module/src/main/cpp/main.cpp:74-76]()

## Architecture-Specific Preparations

One important aspect of target detection is preparing for different device architectures. The module needs special handling for x86 and x86_64 devices since they may need to use NativeBridge to run ARM code.

```mermaid
flowchart TD
    A["preSpecialize()"]
    A -->|"Target detected"| B{"Architecture check"}
    
    B -->|"ARM/ARM64"| C["No special preparation needed"]
    B -->|"x86/x86_64"| D["Load appropriate ARM binary"]
    
    D -->|"x86"| E["Load armeabi-v7a.so"]
    D -->|"x86_64"| F["Load arm64-v8a.so"]
    
    E & F -->|"Save to"| G["memory (data/length)"]
    G --> H["Enable hack"]
    C --> H
    
    H -->|"Later used in"| I["postAppSpecialize()"]
    I -->|"Launch"| J["hack_prepare thread"]
```

For x86 and x86_64 architectures:

1. The module determines which ARM binary version to load:
   - For x86 (32-bit), it loads "zygisk/armeabi-v7a.so"
   - For x86_64 (64-bit), it loads "zygisk/arm64-v8a.so"
2. It opens the binary file from the module directory
3. It memory-maps the file for later use in the hack process
4. The binary data and length are stored for passing to the `hack_prepare` function

This preparation allows the module to use NativeBridge on devices without native ARM support, ensuring compatibility across different device architectures.

Sources: [module/src/main/cpp/main.cpp:55-73]()

## Injection Preparation

Once the target is identified and the appropriate preparations are made, the module initiates the injection process in the `postAppSpecialize` method.

```mermaid
flowchart LR
    A["postAppSpecialize()"]
    A -->|"Check"| B{"enable_hack flag"}
    
    B -->|"true"| C["Create detached thread"]
    B -->|"false"| D["Do nothing"]
    
    C -->|"Runs"| E["hack_prepare()"]
    E -->|"Passes"| F["game_data_dir"]
    E -->|"Passes"| G["ARM binary data (if needed)"]
    
    F & G -->|"Begin"| H["Dumping process"]
```

The injection preparation consists of:

1. Checking the `enable_hack` flag that was set during application detection
2. If enabled, creating a new detached thread that runs the `hack_prepare` function
3. Passing the application's data directory path to the thread
4. For x86/x86_64 architectures, also passing the ARM binary data and length

By running the hack process in a separate thread, the module allows the main application initialization to continue normally while it prepares for dumping IL2CPP metadata.

Sources: [module/src/main/cpp/main.cpp:33-38]()

## Data Flow Diagram

The following diagram illustrates the complete data flow during the target application detection process:

```mermaid
graph TD
    subgraph "Configuration"
        A["game.h: GamePackageName"]
    end
    
    subgraph "Zygisk Module"
        B["MyModule"]
        C["preAppSpecialize()"]
        D["preSpecialize()"]
        E["postAppSpecialize()"]
        F["enable_hack flag"]
        G["game_data_dir"]
        H["ARM binary data/length"]
    end
    
    subgraph "Target Process"
        I["hack_prepare()"]
        J["Dumping Process"]
    end
    
    A -->|"Defines target"| D
    B -->|"Contains"| C
    C -->|"Calls"| D
    D -->|"Compares package"| A
    D -->|"Sets"| F
    D -->|"Stores"| G
    D -->|"Prepares"| H
    
    B -->|"Contains"| E
    E -->|"Checks"| F
    E -->|"If true, launches thread"| I
    I -->|"Uses"| G
    I -->|"May use"| H
    I -->|"Starts"| J
```

Sources: [module/src/main/cpp/main.cpp](), [module/src/main/cpp/game.h]()

## Summary

The target application detection system in Zygisk-Il2CppDumper provides a precise and efficient mechanism for identifying the specified Unity application and preparing for IL2CPP metadata extraction. The key components are:

1. A simple configuration in `game.h` defining the target package name
2. Zygisk integration via `preAppSpecialize` and `postAppSpecialize` to detect the target during process creation
3. Architecture-specific preparation for cross-architecture compatibility
4. Thread creation to start the dumping process without blocking the main application initialization

This design ensures that the module only affects the intended application and properly prepares for the specific device architecture, providing a foundation for the subsequent IL2CPP dumping operations.

---

# Page: Module Lifecycle

# Module Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [module/src/main/cpp/main.cpp](module/src/main/cpp/main.cpp)

</details>



This document explains the lifecycle of the Zygisk-Il2CppDumper module and how it interacts with the Android Zygote process. Understanding this lifecycle is crucial for developers who want to modify or extend the module functionality. For information about how the module identifies target applications, see [Target Application Detection](#3.1).

## Overview of Zygisk Module Lifecycle

The Zygisk-Il2CppDumper module follows a specific lifecycle defined by the Zygisk framework, which allows modules to hook into the Zygote process and interact with app processes during their initialization.

```mermaid
flowchart TD
    A["Module Installation"] --> B["Module Loading"]
    B --> C["App Process Creation"]
    
    C --> D["Pre-Specialization Phase"]
    D --> E{"Target Game?"}
    
    E -->|"Yes"| F["Prepare for Injection"]
    E -->|"No"| G["Disable Module"]
    
    F --> H["Post-Specialization Phase"]
    G --> I["Module Closed"]
    
    H --> J["Start Hack Thread"]
    J --> K["IL2CPP Dumping Process"]
</flowchart>
```

Sources: [module/src/main/cpp/main.cpp:18-78]()

## Module Class Implementation

The module is implemented as a class that inherits from the Zygisk ModuleBase interface, providing the necessary lifecycle methods.

```mermaid
classDiagram
    class ModuleBase {
        <<interface>>
        +onLoad(Api*, JNIEnv*)
        +preAppSpecialize(AppSpecializeArgs*)
        +postAppSpecialize(AppSpecializeArgs*)
        +preServerSpecialize(ServerSpecializeArgs*)
        +postServerSpecialize(ServerSpecializeArgs*)
    }
    
    class MyModule {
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
    
    ModuleBase <|-- MyModule : implements
```

Sources: [module/src/main/cpp/main.cpp:18-78]()

## Lifecycle Methods

### 1. Module Loading

When Zygisk loads the module, the `onLoad` method is called first.

```mermaid
sequenceDiagram
    participant Zygisk
    participant MyModule as "MyModule"
    
    Zygisk->>MyModule: onLoad(Api* api, JNIEnv* env)
    MyModule->>MyModule: Store api and env references
```

The `onLoad` method is implemented as follows:

```cpp
void onLoad(Api *api, JNIEnv *env) override {
    this->api = api;
    this->env = env;
}
```

Sources: [module/src/main/cpp/main.cpp:20-23]()

### 2. Pre-Specialization Phase

Before an app process is specialized, the `preAppSpecialize` method is called.

```mermaid
sequenceDiagram
    participant Zygote
    participant MyModule as "MyModule"
    participant preSpecialize as "preSpecialize()"
    
    Zygote->>MyModule: preAppSpecialize(AppSpecializeArgs* args)
    MyModule->>MyModule: Get package_name from args->nice_name
    MyModule->>MyModule: Get app_data_dir from args->app_data_dir
    MyModule->>preSpecialize: preSpecialize(package_name, app_data_dir)
    preSpecialize->>preSpecialize: Check if package_name matches GamePackageName
    
    alt package_name matches GamePackageName
        preSpecialize->>preSpecialize: enable_hack = true
        preSpecialize->>preSpecialize: Copy app_data_dir to game_data_dir
        
        alt Architecture is x86 or x86_64
            preSpecialize->>preSpecialize: Load appropriate ARM binary
        end
    else package_name doesn't match
        preSpecialize->>Zygote: setOption(DLCLOSE_MODULE_LIBRARY)
    end
    
    MyModule->>MyModule: Release string resources
```

Sources: [module/src/main/cpp/main.cpp:25-31](), [module/src/main/cpp/main.cpp:48-77]()

The key activities in the pre-specialization phase are:

1. Extracting the package name and app data directory
2. Checking if the current app is the target game
3. If it is the target game:
   - Enabling the hack flag
   - Storing the app data directory
   - For x86/x86_64 architectures, loading the appropriate ARM binary
4. If it's not the target game, telling Zygisk to close the module library

### 3. Post-Specialization Phase

After an app process is specialized, the `postAppSpecialize` method is called.

```mermaid
sequenceDiagram
    participant Zygote
    participant MyModule as "MyModule"
    participant HackThread as "Hack Thread"
    
    Zygote->>MyModule: postAppSpecialize(AppSpecializeArgs* args)
    
    alt enable_hack is true
        MyModule->>HackThread: Create new thread running hack_prepare
        MyModule->>HackThread: Pass game_data_dir, data, length
        MyModule->>HackThread: detach()
    end
```

Sources: [module/src/main/cpp/main.cpp:33-38]()

If the current app is the target game (as determined in the pre-specialization phase), a new thread is created to run the `hack_prepare` function. This thread is detached, allowing it to continue executing independently while the module can be unloaded.

## Memory Management and Architecture Considerations

The module implements special handling for different architectures. On x86 and x86_64 devices, ARM binaries are loaded into memory to be used with native bridge functionality.

```mermaid
flowchart TD
    A["preSpecialize() called"] --> B{"Architecture?"}
    
    B -->|"x86"| C["Load armeabi-v7a.so"]
    B -->|"x86_64"| D["Load arm64-v8a.so"]
    B -->|"ARM/ARM64"| E["No special handling needed"]
    
    C --> F["Map binary into memory"]
    D --> F
    
    F --> G["Pass binary data to hack_prepare"]
    E --> H["Call hack_prepare with NULL data"]
    
    G --> I["Architecture-specific handling in hack.cpp"]
    H --> I
```

Sources: [module/src/main/cpp/main.cpp:55-73]()

## Module Registration

The module is registered with Zygisk using the `REGISTER_ZYGISK_MODULE` macro:

```cpp
REGISTER_ZYGISK_MODULE(MyModule)
```

This macro ensures that Zygisk can find and load the module when the system starts.

Sources: [module/src/main/cpp/main.cpp:80]()

## Complete Lifecycle Sequence

```mermaid
sequenceDiagram
    participant Magisk
    participant Zygisk
    participant MyModule
    participant Zygote
    participant AppProcess as "App Process"
    participant HackThread
    participant Il2CppDumper
    
    Magisk->>Zygisk: Load Zygisk modules
    Zygisk->>MyModule: Load module
    Zygisk->>MyModule: onLoad(api, env)
    MyModule->>MyModule: Store api and env
    
    Note over Zygote: New app process creation
    Zygote->>Zygisk: New process forked
    Zygisk->>MyModule: preAppSpecialize(args)
    MyModule->>MyModule: Check package name
    
    alt Target game detected
        MyModule->>MyModule: enable_hack = true
        MyModule->>MyModule: Store game_data_dir
        alt x86/x86_64 architecture
            MyModule->>MyModule: Load ARM binary
        end
    else Not target game
        MyModule->>Zygisk: setOption(DLCLOSE_MODULE_LIBRARY)
    end
    
    Zygote->>AppProcess: Specialize process
    Zygisk->>MyModule: postAppSpecialize(args)
    
    alt enable_hack is true
        MyModule->>HackThread: Create and detach thread
        HackThread->>HackThread: hack_prepare(game_data_dir, data, length)
        HackThread->>Il2CppDumper: Initialize and start dumping
        Il2CppDumper->>Il2CppDumper: Extract metadata and write dump.cs
    end
```

Sources: [module/src/main/cpp/main.cpp:18-80]()

## Lifecycle State Management

The following table summarizes the key state variables managed throughout the module lifecycle:

| Variable | Type | Purpose | Set During |
|----------|------|---------|-----------|
| `api` | `Api*` | Interface to Zygisk functionality | `onLoad` |
| `env` | `JNIEnv*` | JNI environment for Java interaction | `onLoad` |
| `enable_hack` | `bool` | Flag indicating target app detected | `preSpecialize` |
| `game_data_dir` | `char*` | Path to game data directory | `preSpecialize` |
| `data` | `void*` | Pointer to ARM binary (for x86/x86_64) | `preSpecialize` |
| `length` | `size_t` | Size of ARM binary data | `preSpecialize` |

Sources: [module/src/main/cpp/main.cpp:41-46]()

## Memory Management Considerations

The module allocates memory for `game_data_dir` using `new char[]` in the `preSpecialize` method. This memory is passed to the `hack_prepare` function in a detached thread. The thread takes ownership of this memory and is responsible for freeing it when no longer needed.

For x86/x86_64 architectures, the module also maps an ARM binary into memory using `mmap`. This mapped memory is also passed to the `hack_prepare` function, which must handle unmapping it when appropriate.

Sources: [module/src/main/cpp/main.cpp:52-73]()

## Conclusion

The Zygisk-Il2CppDumper module follows a well-defined lifecycle that allows it to:

1. Detect when the target game is starting
2. Prepare necessary resources
3. Launch a separate thread to perform IL2CPP metadata extraction
4. Cleanly unload for non-target applications

Understanding this lifecycle is essential for maintaining or extending the module, as it ensures proper resource management and effective integration with the Zygote process.

---

# Page: Architecture Handling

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

# Page: NativeBridge Integration

# NativeBridge Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [module/src/main/cpp/hack.cpp](module/src/main/cpp/hack.cpp)

</details>



This page explains how Zygisk-Il2CppDumper uses Android's NativeBridge technology to run ARM code on x86 devices, enabling cross-architecture compatibility for the dumper. For information about general architecture handling, see [Architecture Handling](#4), and for details on Il2Cpp library loading, see [Il2Cpp Library Loading](#4.2).

## Purpose and Scope

The NativeBridge integration enables Zygisk-Il2CppDumper to function on x86 and x86_64 Android devices by leveraging Android's native bridge implementation (usually Houdini or Rosetta) to execute ARM-compiled code. This is particularly important since many Android games and applications with Il2Cpp are compiled for ARM architecture, but need to run on x86 devices like emulators or certain Intel-based tablets.

Sources: [module/src/main/cpp/hack.cpp:86-112](), [module/src/main/cpp/hack.cpp:114-187]()

## NativeBridge System Overview

The NativeBridge integration allows ARM code to be executed on x86 devices through Android's binary translation layer. Zygisk-Il2CppDumper leverages this capability to ensure consistent operation across different device architectures.

```mermaid
flowchart TD
    A["hack_prepare()"] -->|"Check architecture"| B{"Architecture?"}
    
    B -->|"ARM/AArch64"| C["Direct execution"]
    B -->|"x86/x86_64"| D["NativeBridgeLoad()"]
    
    D -->|"Locate native bridge"| E["Get native bridge library"]
    E -->|"Find Houdini/bridge"| F["Load NativeBridgeCallbacks"]
    
    F -->|"API level check"| G{"API Level?"}
    
    G -->|">= 26"| H["loadLibraryExt()"]
    G -->|"< 26"| I["loadLibrary()"]
    
    H & I -->|"Get function pointer"| J["getTrampoline() for JNI_OnLoad"]
    J -->|"Execute ARM code"| K["Start hack_thread"]
    
    C -->|"Skip bridge"| L["JNI_OnLoad directly"]
    L --> K
    
    K -->|"Process target"| M["hack_start()"]
    M -->|"Find and dump"| N["il2cpp_dump()"]
```

Sources: [module/src/main/cpp/hack.cpp:189-201](), [module/src/main/cpp/hack.cpp:114-187]()

## NativeBridge Callbacks Interface

The system interacts with Android's NativeBridge through a callbacks interface structure. This structure provides methods to load libraries, get function trampolines, and other operations necessary for cross-architecture execution.

```mermaid
classDiagram
    class NativeBridgeCallbacks {
        +uint32_t version
        +void* initialize
        +void* (*loadLibrary)(const char*, int)
        +void* (*getTrampoline)(void*, const char*, const char*, uint32_t)
        +void* isSupported
        +void* getAppEnv
        +void* isCompatibleWith
        +void* getSignalHandler
        +void* unloadLibrary
        +void* getError
        +void* isPathSupported
        +void* initAnonymousNamespace
        +void* createNamespace
        +void* linkNamespaces
        +void* (*loadLibraryExt)(const char*, int, void*)
    }
```

Sources: [module/src/main/cpp/hack.cpp:92-112]()

## NativeBridge Detection and Loading

The system automatically detects whether NativeBridge is needed based on the device architecture and configures itself accordingly.

### Detection Process

1. The `hack_prepare` function determines the device architecture
2. On x86/x86_64 devices, it attempts to use NativeBridge
3. If NativeBridge fails or is not needed (on ARM devices), it falls back to direct execution

```mermaid
sequenceDiagram
    participant HackPrepare as "hack_prepare()"
    participant NBLoad as "NativeBridgeLoad()"
    participant Android as "Android System"
    participant HackStart as "hack_start()"
    
    HackPrepare->>HackPrepare: Check architecture
    
    alt x86/x86_64 architecture
        HackPrepare->>NBLoad: Try using NativeBridge
        NBLoad->>Android: Get JavaVM pointer
        NBLoad->>Android: Check library directory
        
        alt Not an x86 library directory
            NBLoad->>Android: Query native bridge property
            NBLoad->>Android: Load libhoudini.so or alternative
            NBLoad->>Android: Get NativeBridgeCallbacks
            NBLoad->>NBLoad: Create memory file for ARM code
            
            alt API level >= 26
                NBLoad->>Android: Use loadLibraryExt()
            else API level < 26
                NBLoad->>Android: Use loadLibrary()
            end
            
            NBLoad->>Android: Get JNI_OnLoad via getTrampoline()
            NBLoad->>HackStart: Execute ARM code
            NBLoad->>HackPrepare: Return success
        else Is x86 library directory
            NBLoad->>HackPrepare: Return failure
        end
        
        alt NativeBridge success
            HackPrepare->>HackPrepare: Skip direct execution
        else NativeBridge failure
            HackPrepare->>HackStart: Fall back to direct execution
        end
    else ARM/AArch64 architecture
        HackPrepare->>HackStart: Direct execution
    end
```

Sources: [module/src/main/cpp/hack.cpp:189-201](), [module/src/main/cpp/hack.cpp:114-149]()

## Memory Management for ARM Code

To enable ARM code execution on x86 devices, the system employs specific memory management techniques:

1. Creates a memory file descriptor using `memfd_create`
2. Maps the memory into the process space
3. Copies the ARM native library into the mapped memory
4. Loads the library from the memory file descriptor using NativeBridge

This approach ensures that the ARM code can be properly loaded and executed by the native bridge without requiring the code to be written to actual storage.

| Step | Function | Purpose |
|------|----------|---------|
| 1 | `syscall(__NR_memfd_create, "anon", MFD_CLOEXEC)` | Create anonymous memory file |
| 2 | `mmap(nullptr, length, PROT_WRITE, MAP_SHARED, fd, 0)` | Map memory into process space |
| 3 | `memcpy(mem, data, length)` | Copy ARM code to mapped memory |
| 4 | `loadLibraryExt` or `loadLibrary` | Load the ARM library via NativeBridge |

Sources: [module/src/main/cpp/hack.cpp:158-173]()

## API Level Compatibility

The NativeBridge integration handles different Android API levels with specific approaches:

### API Level 26 and Above

For Android Oreo (API 26) and newer versions, the system uses the extended library loading function that supports namespaces:

```
callbacks->loadLibraryExt(path, RTLD_NOW, (void *) 3)
```

### API Level Below 26

For older Android versions, the system uses the standard library loading function:

```
callbacks->loadLibrary(path, RTLD_NOW)
```

Sources: [module/src/main/cpp/hack.cpp:169-173]()

## Architecture-Specific Code Execution

The system employs different execution paths based on device architecture:

```mermaid
flowchart LR
    A["Zygisk-Il2CppDumper"] --> B{"Architecture?"}
    
    B -->|"ARM/AArch64"| C["Direct JNI_OnLoad"]
    B -->|"x86/x86_64"| D["NativeBridge Path"]
    
    C -->|"Launch thread"| E["hack_start()"]
    D -->|"Load ARM library via bridge"| F["getTrampoline(JNI_OnLoad)"]
    F -->|"Execute ARM function"| E
    
    E -->|"Find libil2cpp.so"| G["il2cpp_api_init()"]
    G --> H["il2cpp_dump()"]
```

### ARM/AArch64 Execution

On ARM devices, the system directly defines a `JNI_OnLoad` function that starts a thread to execute `hack_start`.

### x86/x86_64 Execution

On x86 devices, the system:
1. Loads the ARM native library via NativeBridge
2. Gets a function pointer to `JNI_OnLoad` using `getTrampoline`
3. Executes the ARM code through the trampoline

Sources: [module/src/main/cpp/hack.cpp:194-200](), [module/src/main/cpp/hack.cpp:203-212]()

## Error Handling and Fallbacks

The NativeBridge integration includes robust error handling:

1. If NativeBridge initialization fails or is not available
2. If the device is already running on the appropriate architecture
3. If loading the ARM library through the bridge fails

In all these cases, the system falls back to the direct execution path, ensuring that the dumper can still operate even if the optimal execution method isn't available.

Sources: [module/src/main/cpp/hack.cpp:133-142](), [module/src/main/cpp/hack.cpp:176-186](), [module/src/main/cpp/hack.cpp:194-200]()

---

# Page: Il2Cpp Library Loading

# Il2Cpp Library Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [module/src/main/cpp/hack.cpp](module/src/main/cpp/hack.cpp)
- [module/src/main/cpp/hack.h](module/src/main/cpp/hack.h)

</details>



## Purpose and Scope

This document explains how Zygisk-Il2CppDumper loads and interacts with the target game's `libil2cpp.so` library. This is a critical component of the system, as the Il2Cpp runtime library contains all the metadata that the dumper needs to extract. This page covers the specific mechanisms used to locate, load, and interface with the library across different device architectures. For information about how the dumped metadata is processed, see [Il2Cpp Dumping System](#2).

## Overview of Il2Cpp Library Loading Process

The Il2Cpp library loading process is designed to be robust and cross-architecture compatible. It handles various scenarios including retry logic, architecture detection, and uses Android's native bridge capabilities when necessary.

```mermaid
flowchart TD
    A["hack_prepare()"] --> B{"Detect Architecture"}
    B -->|"ARM/AArch64"| C["Start hack thread directly"]
    B -->|"x86/x86_64"| D["Try NativeBridge loading"]
    
    C --> E["hack_start()"]
    D -->|"Success"| F["Execute ARM code via NativeBridge"]
    D -->|"Failure"| E
    
    E --> G["Attempt to load libil2cpp.so"]
    G -->|"Not found"| H["Wait 1 second"]
    H --> G
    
    G -->|"Success"| I["Initialize Il2Cpp API"]
    I --> J["Execute dumping process"]
    
    style A stroke-width:2px
    style E stroke-width:2px
    style G stroke-width:2px
    style I stroke-width:2px
```

Sources: [module/src/main/cpp/hack.cpp:20-36](), [module/src/main/cpp/hack.cpp:189-201]()

## Library Loading Functions

The system uses several key functions to manage the Il2Cpp library loading process across different architectures:

| Function | Purpose | Architecture |
|----------|---------|--------------|
| `hack_prepare()` | Entry point that determines architecture and initiates loading | All |
| `hack_start()` | Attempts to load libil2cpp.so with retry logic | All |
| `NativeBridgeLoad()` | Loads ARM libraries on x86 devices through Android's native bridge | x86/x86_64 |
| `JNI_OnLoad()` | Entry point for library loading on ARM devices | ARM/AArch64 |

Sources: [module/src/main/cpp/hack.cpp:20-36](), [module/src/main/cpp/hack.cpp:114-187](), [module/src/main/cpp/hack.cpp:189-201](), [module/src/main/cpp/hack.cpp:203-212]()

## Direct Library Loading Process

The direct library loading process is implemented in the `hack_start()` function, which employs a retry mechanism to ensure the library is successfully loaded.

```mermaid
sequenceDiagram
    participant App as "Target Game Process"
    participant Dumper as "Il2CppDumper Module"
    participant Il2cpp as "libil2cpp.so"
    
    Dumper->>Dumper: "hack_start(game_data_dir)"
    loop Up to 10 attempts
        Dumper->>Il2cpp: "xdl_open(\"libil2cpp.so\", 0)"
        alt Library Found
            Il2cpp-->>Dumper: "Handle to library"
            Dumper->>Dumper: "il2cpp_api_init(handle)"
            Dumper->>Dumper: "il2cpp_dump(game_data_dir)"
            Dumper-->>App: "Exit loop, dump completed"
        else Library Not Found
            Il2cpp-->>Dumper: "NULL handle"
            Dumper->>Dumper: "sleep(1) - Wait 1 second"
            Note over Dumper: "Try again in next iteration"
        end
    end
    
    alt No successful load after 10 attempts
        Dumper->>Dumper: "Log error: libil2cpp.so not found"
    end
```

Sources: [module/src/main/cpp/hack.cpp:20-36]()

The retry mechanism is particularly important because:
1. The target game may still be in the process of loading its libraries when our module runs
2. Some games load the Il2Cpp library dynamically after startup
3. System resources may temporarily prevent the library from being accessed

## Cross-Architecture Loading with NativeBridge

For x86 devices running ARM-compiled games through emulation, the system uses Android's native bridge (typically Houdini) to load and interact with the libil2cpp.so library.

```mermaid
flowchart TD
    A["NativeBridgeLoad()"] --> B["Wait for Houdini initialization"]
    B --> C["Get Java VM"]
    C --> D["Get native library directory path"]
    
    D --> E{"Check architecture"}
    E -->|"Already x86"| F["No need for NativeBridge"]
    E -->|"ARM on x86"| G["Load native bridge library"]
    
    G --> H["Get NativeBridgeCallbacks"]
    H --> I["Create memory file descriptor"]
    I --> J["Map ARM library into memory"]
    
    J --> K{"API Level check"}
    K -->|"≥26"| L["Use loadLibraryExt()"]
    K -->|"<26"| M["Use loadLibrary()"]
    
    L --> N["Get JNI_OnLoad trampoline"]
    M --> N
    N --> O["Execute JNI_OnLoad to start ARM dumper"]
    
    style A stroke-width:2px
    style G stroke-width:2px
    style N stroke-width:2px
    style O stroke-width:2px
```

Sources: [module/src/main/cpp/hack.cpp:114-187]()

The NativeBridge loading process involves several key steps:
1. Obtaining the Java VM and application context to determine the library directory
2. Checking if NativeBridge is actually needed (skipped on native ARM devices)
3. Loading the appropriate native bridge implementation (usually libhoudini.so)
4. Creating a memory-mapped file to pass the ARM code to the native bridge
5. Using the appropriate API based on Android version to load the library
6. Getting a "trampoline" function pointer to execute the ARM code's JNI_OnLoad

## Architecture-Specific Initialization

The system handles the initialization process differently depending on the device architecture:

```mermaid
classDiagram
    class "hack_prepare()" {
        +Detect architecture
        +Handle ARM/x86 differently
        +Pass game_data_dir
    }
    
    class "x86 Path" {
        +Try NativeBridgeLoad()
        +Fall back to hack_start()
    }
    
    class "ARM Path" {
        +Direct hack_start() call
    }
    
    class "NativeBridgeLoad()" {
        +Load Houdini
        +Map ARM code into memory
        +Execute via trampoline
    }
    
    class "hack_start()" {
        +Try loading libil2cpp.so
        +Retry up to 10 times
        +Initialize Il2Cpp API
        +Execute dumping process
    }
    
    class "JNI_OnLoad()" {
        +ARM entry point
        +Start thread for hack_start()
    }
    
    "hack_prepare()" --> "x86 Path" : x86/x86_64
    "hack_prepare()" --> "ARM Path" : ARM/AArch64
    "x86 Path" --> "NativeBridgeLoad()"
    "x86 Path" --> "hack_start()" : fallback
    "ARM Path" --> "hack_start()"
    "NativeBridgeLoad()" --> "JNI_OnLoad()" : via trampoline
    "JNI_OnLoad()" --> "hack_start()" : new thread
```

Sources: [module/src/main/cpp/hack.cpp:189-201](), [module/src/main/cpp/hack.cpp:203-212]()

## The NativeBridge API

For x86 devices, the system interacts with Android's native bridge through a clearly defined callback structure:

```mermaid
classDiagram
    class "NativeBridgeCallbacks" {
        +uint32_t version
        +void* initialize
        +void* (*loadLibrary)(const char* libpath, int flag)
        +void* (*getTrampoline)(void* handle, const char* name, const char* shorty, uint32_t len)
        +void* (*loadLibraryExt)(const char* libpath, int flag, void* ns)
        +Other bridge functions...
    }
    
    class "NativeBridgeLoad()" {
        +Get JavaVM
        +Get library directory
        +Load native bridge library
        +Get NativeBridgeCallbacks
        +Create memory file descriptor
        +Map ARM library into memory
        +Load library via native bridge
        +Get and call JNI_OnLoad trampoline
    }
    
    class "GetNativeBridgeLibrary()" {
        +Read ro.dalvik.vm.native.bridge property
        +Return library name (usually "libhoudini.so")
    }
    
    "NativeBridgeLoad()" --> "GetNativeBridgeLibrary()" : get bridge name
    "NativeBridgeLoad()" --> "NativeBridgeCallbacks" : use callbacks
```

Sources: [module/src/main/cpp/hack.cpp:86-90](), [module/src/main/cpp/hack.cpp:92-112]()

## Integration with Il2Cpp API

Once the library is successfully loaded, the system initializes the Il2Cpp API and starts the dumping process:

```mermaid
sequenceDiagram
    participant Lib as "libil2cpp.so"
    participant Hack as "hack_start()"
    participant Api as "il2cpp_api_init()"
    participant Dump as "il2cpp_dump()"
    
    Hack->>Lib: "xdl_open(\"libil2cpp.so\", 0)"
    Lib-->>Hack: "Return handle"
    Hack->>Api: "il2cpp_api_init(handle)"
    Note over Api: "Initialize API function pointers"
    Api-->>Hack: "API initialized"
    Hack->>Dump: "il2cpp_dump(game_data_dir)"
    Note over Dump: "Extract and write metadata"
    Dump-->>Hack: "Dump complete"
```

Sources: [module/src/main/cpp/hack.cpp:20-36]()

## Error Handling and Robustness

The system includes several mechanisms to ensure robust library loading:

1. **Retry Logic**: Attempts to load the library multiple times with delays
2. **Architecture Detection**: Automatically adapts to device architecture
3. **API Level Handling**: Uses appropriate APIs based on Android version
4. **Fallback Mechanisms**: Falls back to direct loading if NativeBridge fails

This comprehensive approach ensures the highest possible compatibility across different devices and game implementations.

Sources: [module/src/main/cpp/hack.cpp:20-36](), [module/src/main/cpp/hack.cpp:114-187](), [module/src/main/cpp/hack.cpp:189-201]()

## Relationship to Overall System

The Il2Cpp library loading component is a critical part of the overall dumping system:

```mermaid
flowchart TD
    A["Zygisk Module Integration"] --> B["Target Application Detection"]
    B --> C["Architecture Detection"]
    
    C --> D["Il2Cpp Library Loading"]
    D --> E["Il2Cpp API Initialization"]
    E --> F["Metadata Extraction"]
    F --> G["C# Code Generation"]
    
    D -->|"ARM devices"| H["Direct library loading"]
    D -->|"x86 devices"| I["NativeBridge loading"]
    
    H --> E
    I --> E
    
    style D stroke-width:2px
    style E stroke-width:2px
```

Sources: [module/src/main/cpp/hack.cpp:20-36](), [module/src/main/cpp/hack.cpp:189-201]()

The library loading process serves as the bridge between the Zygisk injection mechanism and the actual metadata extraction functionality, making it essential to the system's operation.

---

# Page: Building the Module

# Building the Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [build.gradle](build.gradle)
- [module.gradle](module.gradle)
- [module/build.gradle](module/build.gradle)

</details>



This page provides detailed instructions for building the Zygisk-Il2CppDumper module from source code. The document covers both automated and manual build methods, along with customization options for targeting specific games. For information about installing and using the built module, see [Installation and Usage](#6).

## Overview

Zygisk-Il2CppDumper can be built using two different approaches:

1. **GitHub Actions** - A simple, web-based method requiring no local development environment
2. **Android Studio** - A local build method offering more control and customization options

The following diagram illustrates the build workflow for both methods:

```mermaid
flowchart TD
    A["Source Code"] --> B{"Build Method"}
    
    B -->|"GitHub Actions"| C["Fork Repository"]
    B -->|"Android Studio"| D["Clone Repository"]
    
    C --> C1["Go to Actions Tab"]
    C1 --> C2["Run Build Workflow"]
    C2 --> C3["Input Game Package Name"]
    C3 --> C4["Download Artifact"]
    
    D --> D1["Edit game.h"]
    D1 --> D2["Run Gradle Task\n:module:assembleRelease"]
    D2 --> D3["Get ZIP from out/ folder"]
    
    C4 --> E["Magisk Module ZIP"]
    D3 --> E
    
    E --> F["Install in Magisk"]
```

Sources: [README.md:7-19](), [README.zh-CN.md:6-17]()

## Prerequisites

Before building the module, ensure you have:

- For GitHub Actions build:
  - A GitHub account
  - A fork of the Zygisk-Il2CppDumper repository

- For Android Studio build:
  - Android Studio (latest version recommended)
  - Android NDK (version 25.2.9519653 is used in the project)
  - JDK 11+
  - The package name of the target game

Sources: [module/build.gradle:11-11]()

## Module Structure

The built module follows the Magisk module structure with specific Zygisk components:

```mermaid
flowchart TD
    A["Magisk Module ZIP"] --> B["META-INF/"]
    A --> C["zygisk/"]
    A --> D["module.prop"]
    A --> E["customize.sh"]
    
    C --> C1["arm64-v8a.so"]
    C --> C2["armeabi-v7a.so"]
    C --> C3["x86.so"]
    C --> C4["x86_64.so"]
    
    D --> D1["id: zygisk_il2cppdumper"]
    D --> D2["name: Il2CppDumper"]
    D --> D3["version: v1.2.0"]
    D --> D4["versionCode: 1"]
    D --> D5["author: Perfare"]
    D --> D6["description: Il2CppDumper Zygisk version."]
```

Sources: [module/build.gradle:44-79](), [module.gradle:1-9]()

## Building with GitHub Actions

GitHub Actions provides a simple way to build the module without setting up a local development environment.

1. **Fork the repository**
   - Visit the [Zygisk-Il2CppDumper repository](https://github.com/Perfare/Zygisk-Il2CppDumper)
   - Click the "Fork" button in the top-right corner

2. **Access GitHub Actions**
   - Navigate to the "Actions" tab in your forked repository
   - In the left sidebar, click the "Build" workflow

3. **Run the workflow**
   - Above the list of workflow runs, select "Run workflow"
   - In the dialog that appears, enter the package name of your target game
   - Click "Run workflow" to start the build process

4. **Download the module**
   - Once the workflow completes (typically 2-5 minutes), click on the completed run
   - In the "Artifacts" section, download the ZIP file containing your built module

Sources: [README.md:9-15](), [README.zh-CN.md:8-13]()

## Building with Android Studio

Building locally with Android Studio gives you more control over the build process and allows for easier debugging and customization.

1. **Clone the repository**
   - Clone the repository using Git:
     ```
     git clone https://github.com/Perfare/Zygisk-Il2CppDumper.git
     ```
   - Or download and extract the source code ZIP from GitHub

2. **Configure the target game**
   - Open the project in Android Studio
   - Navigate to the `game.h` file
   - Modify the `GamePackageName` to match your target game's package name

3. **Build the module**
   - In Android Studio, open the Gradle sidebar (usually on the right)
   - Navigate to `module` > `Tasks` > `build` 
   - Run the `assembleRelease` task
   - Alternatively, run the following command in the terminal:
     ```
     ./gradlew :module:assembleRelease
     ```

4. **Locate the output**
   - The built module will be available in the `out` directory as a ZIP file
   - The filename will be in the format: `zygisk-il2cppdumper-v1.2.0-release.zip`

Sources: [README.md:16-19](), [README.zh-CN.md:14-17](), [module/build.gradle:84-85](), [build.gradle:30-31]()

## Build Process Details

The following diagram illustrates the technical build process that transforms the source code into a Magisk module:

```mermaid
flowchart TD
    A["Source Code"] --> B["CMake Build"]
    B --> C["Native Libraries (libil2cppdumper.so)"]
    C --> D["Prepare Magisk Files"]
    
    E["Template Files"] --> D
    F["Module Configuration"] --> D
    
    D --> G["Move Libraries to zygisk directory"]
    G --> H["Create ZIP Archive"]
    
    subgraph "Gradle Tasks"
        B
        C
        D["prepareMagiskFiles${variantCapped}"]
        G
        H["zip${variantCapped}"]
    end
```

Sources: [module/build.gradle:36-105]()

During the build process, the following key steps occur:

1. **Native compilation**: CMake compiles the C++ code into libraries for different architectures
2. **Module preparation**: Gradle tasks copy template files and configure the module properties
3. **Library organization**: The built libraries are moved to the appropriate Zygisk directories
4. **ZIP creation**: The final Magisk module ZIP is assembled

The build system supports multiple CPU architectures:
- arm64-v8a (64-bit ARM)
- armeabi-v7a (32-bit ARM)
- x86_64 (64-bit x86)
- x86 (32-bit x86)

Sources: [module/build.gradle:67-78]()

## Customizing the Target Game

To customize the module for a specific game, you need to modify the `GamePackageName` constant in the `game.h` file:

1. Open `game.h` in your code editor
2. Locate the `GamePackageName` definition
3. Replace the existing package name with your target game's package name
4. Save the file and rebuild the module

This constant is used by the module to determine which process to attach to and where to store the dumped data.

### Advanced Customization

For more advanced customization, you can modify:

- **Module metadata**: Edit `module.gradle` to change the module name, version, author, or description
- **Native code**: Modify the C++ code in the `src/main/cpp` directory to change the dumping behavior
- **Build settings**: Edit `module/build.gradle` to change build configurations

Sources: [module.gradle:1-9]()

## Troubleshooting

Common build issues and their solutions:

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Build fails with NDK error | Missing or incompatible NDK | Install NDK version 25.2.9519653 via Android Studio SDK Manager |
| `game.h` not found | Incorrect project structure | Ensure you're opening the correct root project in Android Studio |
| Permission errors during build | File permission issues | Run `chmod +x gradlew` to make the Gradle wrapper executable |
| ZIP task fails | Output directory issue | Ensure the `out` directory exists and is writable |

## Related Pages

- For information about installing and using the built module, see [Installation and Usage](#6)
- For details about the Zygisk module implementation, see [Zygisk Module Implementation](#3)
- For information about architecture handling, see [Architecture Handling](#4)

---

# Page: GitHub Actions Build

# GitHub Actions Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



## Purpose and Scope

This page explains how to build the Zygisk-Il2CppDumper module using GitHub Actions. GitHub Actions provides a convenient way to build the module without requiring a local development environment, making it accessible to users who don't have Android Studio or the Android SDK installed. For building the module locally with full control over the source code, see [Android Studio Build](#5.2).

Sources: [README.md:8-15]()

## Step-by-Step Build Guide

### 1. Fork the Repository

- Navigate to the Zygisk-Il2CppDumper repository
- Click the "Fork" button in the top-right corner
- Wait for the forking process to complete

### 2. Access the Actions Tab

- In your forked repository, navigate to the "Actions" tab
- GitHub may show a notification that workflows are disabled in forked repositories
- If prompted, click "I understand my workflows, go ahead and enable them"

### 3. Run the Build Workflow

- In the left sidebar, click the "Build" workflow
- Above the list of workflow runs, click the "Run workflow" button
- A dialog will appear for configuring the workflow

### 4. Configure and Start the Build

- In the dialog, enter the package name of the game you want to target
- The package name typically follows the format `com.company.gamename`
- Click "Run workflow" to start the build process

### 5. Download the Build Artifact

- Wait for the workflow to complete (typically a few minutes)
- Once complete, click on the workflow run
- Scroll down to the "Artifacts" section
- Click on the artifact (usually named "Zygisk-Il2CppDumper") to download it

Sources: [README.md:9-15]()

## Build Process Details

### GitHub Actions Workflow Diagram

The following diagram illustrates how the GitHub Actions workflow interacts with the codebase to produce the Magisk module:

```mermaid
flowchart TD
    A["GitHub Actions workflow"] --> B["Execute build.yml workflow"]
    B --> C["Set GamePackageName constant"]
    C --> D["Execute module:assembleRelease"]
    D --> E["Create Magisk module ZIP"]
    E --> F["Upload artifact"]
    
    C --> G["game.h file modification"]
    D --> H["build.gradle execution"]
    E --> I["module.prop generation"]
    
    subgraph "Code_Entity_Space"
        G["GamePackageName in game.h"]
        H["assembleRelease Gradle task"]
        I["module.prop with metadata"]
    end
```

Sources: [README.md:14-15](), [README.md:17-19]()

### Module Archive Structure

The GitHub Actions build produces a ZIP file with the following structure:

```mermaid
flowchart TD
    ZipFile["Zygisk-Il2CppDumper.zip"] --> META["META-INF/"]
    ZipFile --> Zygisk["zygisk/"]
    ZipFile --> ModuleProp["module.prop"]
    ZipFile --> CustomizeSh["customize.sh"]
    
    META --> Android["com/google/android/"]
    Android --> UpdateBinary["update-binary"]
    Android --> UpdaterScript["updater-script"]
    
    Zygisk --> Arm64["arm64-v8a.so"]
    Zygisk --> Arm32["armeabi-v7a.so"]
    Zygisk --> X86["x86.so"]
    Zygisk --> X86_64["x86_64.so"]
    
    ModuleProp --> Metadata["Module metadata"]
    Metadata --> ModuleId["id=zygisk_il2cppdumper"]
    Metadata --> ModuleName["name=Zygisk-Il2CppDumper"]
    Metadata --> PackageName["GamePackageName configuration"]
```

Sources: [README.md:15-19]()

## How the Build Works

When you run the GitHub Actions workflow and provide a game package name, these steps occur automatically:

1. The workflow clones the repository
2. It modifies the `game.h` file to include your specified game package name
3. It compiles the module for multiple architectures (arm64-v8a, armeabi-v7a, x86, x86_64)
4. It packages everything into a Magisk module ZIP file
5. It makes the ZIP available for download as an artifact

This automation eliminates the need to set up a development environment locally.

Sources: [README.md:9-15]()

## Technical Implementation

The GitHub Actions workflow essentially performs the same operations as a local build, but in an automated environment:

1. It sets the `GamePackageName` constant in `game.h` based on your input
2. It runs the Gradle task `:module:assembleRelease` to compile the native code
3. It packages the compiled libraries and required Magisk module files into a ZIP

This is equivalent to manually editing the `game.h` file and running the build task locally, but without requiring any setup on your part.

## Using the Built Module

After downloading the ZIP file:

1. Transfer the ZIP file to your Android device
2. Open Magisk Manager
3. Go to the Modules section
4. Click "Install from storage" and select the ZIP file
5. Reboot your device
6. Launch the target game
7. The `dump.cs` file will be generated in `/data/data/GamePackageName/files/`

Sources: [README.md:20-21]()

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| Workflow not visible | Make sure you've enabled Actions in your forked repository |
| Build fails | Check that you've entered a valid package name |
| Module not working | Verify that you have Zygisk enabled in Magisk settings |
| No dump.cs generated | Check that the game uses IL2CPP and that you've used the correct package name |

### Invalid Package Name

Ensure that the package name follows the standard format (e.g., `com.company.gamename`). You can find the correct package name by:

1. Installing the game on your device
2. Opening Settings > Apps > [Game Name]
3. Looking for "Application ID" or "Package Name"

Sources: [README.md:7-21]()

## Next Steps

After successfully building the module:

- Proceed to [Magisk Installation](#6.1) for detailed installation instructions
- Learn about [Using the Dumped Data](#6.2) to understand what to do with the generated `dump.cs` file
- For customizing the module beyond just changing the package name, see [Customizing the Target Game](#5.3)

---

# Page: Android Studio Build

# Android Studio Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [build.gradle](build.gradle)
- [module/build.gradle](module/build.gradle)
- [module/src/main/cpp/CMakeLists.txt](module/src/main/cpp/CMakeLists.txt)

</details>



This page explains how to build the Zygisk-Il2CppDumper module locally using Android Studio. Local building gives you full control over the module configuration and build parameters. For a simpler approach using the GitHub Actions cloud build process, see [GitHub Actions Build](#5.1).

## Prerequisites

Before building the module using Android Studio, you need to have the following components installed:

- Android Studio (latest stable version recommended)
- Android SDK
- Android NDK (version 25.2.9519653 is specified in the build files)
- Gradle (automatically managed by Android Studio)
- Git (for cloning the repository)

## Build Workflow Overview

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Open Project in Android Studio"]
    B --> C["Configure Target Game"]
    C --> D["Run Gradle Build Task"]
    D --> E["Locate Output ZIP File"]
    E --> F["Install Module via Magisk"]
    
    C -.-> C1["Edit game.h: Set GamePackageName"]
    D -.-> D1[":module:assembleRelease task"]
    E -.-> E1["ZIP file in 'out' directory"]
```

Sources: [README.md:16-19](), [README.zh-CN.md:14-17]()

## Detailed Build Instructions

### 1. Clone the Repository

First, clone the Zygisk-Il2CppDumper repository to your local machine:

```
git clone https://github.com/Perfare/Zygisk-Il2CppDumper.git
cd Zygisk-Il2CppDumper
```

### 2. Configure the Target Game

Before building, you need to specify which game you want to target by modifying the `game.h` file:

1. Open the project in Android Studio
2. Locate and edit the `game.h` file
3. Modify the `GamePackageName` value to the package name of your target game (e.g., `com.example.game`)

The package name is the unique identifier for the Android application you want to dump. You can find it in the game's Google Play Store URL or by using an app like "App Inspector."

### 3. Build the Module

#### Using the Gradle Task

To build the module, run the `:module:assembleRelease` Gradle task in Android Studio:

1. Open the Gradle tab (usually on the right side of Android Studio)
2. Navigate to `module` > `Tasks` > `build`
3. Double-click on `assembleRelease`

Alternatively, you can use the Gradle command line:

```
./gradlew :module:assembleRelease
```

#### Build Process Details

```mermaid
flowchart TD
    A["assembleRelease Gradle Task"] --> B["Compile C++ Code via CMake"]
    B --> C["Package Library Files"]
    C --> D["Prepare Magisk Module Files"]
    D --> E["Create ZIP Archive"]
    
    B -.-> B1["main.cpp, hack.cpp, il2cpp_dump.cpp"]
    C -.-> C1["Libraries for multiple architectures"]
    D -.-> D1["Copy template files and compiled libraries"]
    E -.-> E1["Generate in 'out' directory"]
```

Sources: [module/build.gradle:36-107](), [module/src/main/cpp/CMakeLists.txt:1-47]()

The build process performs these key steps:

1. **C++ Compilation**: Compiles the native code using CMake
2. **Library Processing**: Strips and prepares the native libraries
3. **Module Packaging**: Assembles the Magisk module structure
4. **ZIP Creation**: Creates the final installable ZIP package

### 4. Locate the Build Output

After successful compilation, the Magisk module ZIP file will be generated in the `out` directory of the project root. The filename will follow this pattern:

```
zygisk-il2cppdumper-[version]-release.zip
```

This ZIP file contains the compiled module ready for installation via Magisk.

Sources: [module/build.gradle:41-85]()

## Build Configuration Details

### Gradle Build Files Structure

The project uses multiple Gradle files to configure the build process:

| File | Purpose |
|------|---------|
| `build.gradle` | Root project configuration, defines global properties |
| `module.gradle` | Shared module properties (imported by module/build.gradle) |
| `module/build.gradle` | Module-specific build configuration |

Sources: [build.gradle:1-36](), [module/build.gradle:1-107]()

### CMake Configuration

The native code is built using CMake with specific configuration parameters defined in `CMakeLists.txt`:

```mermaid
flowchart TD
    A["CMakeLists.txt"] --> B["Set C++20 Standard"]
    A --> C["Configure Compiler Flags"]
    A --> D["Set Up Include Directories"]
    A --> E["Define Source Files"]
    A --> F["Create Shared Library Target"]
    
    C -.-> C1["Debug/Release-specific flags"]
    E -.-> E1["main.cpp, hack.cpp, il2cpp_dump.cpp, xdl sources"]
    F -.-> F1["Link against log library"]
```

Sources: [module/src/main/cpp/CMakeLists.txt:1-47]()

Key aspects of the native code compilation:

- Uses C++20 standard
- Optimizes for release builds with `-O2` and visibility control
- Includes debugging symbols in debug builds
- Strips symbols and comments from release builds
- Links against the Android log library

## Advanced Gradle Tasks

The build system includes several additional Gradle tasks that can be useful during development:

| Task | Description |
|------|-------------|
| `zip[Variant]` | Creates the Magisk module ZIP (automatic) |
| `push[Variant]` | Pushes the module to `/data/local/tmp/` on device |
| `flash[Variant]` | Installs the module using Magisk |
| `flashAndReboot[Variant]` | Installs and then reboots the device |

To use these tasks, replace `[Variant]` with the build variant (e.g., `Release`).

Example:
```
./gradlew :module:pushRelease
```

Sources: [module/build.gradle:88-103]()

## Using the Built Module

Once the module is built, you can install it in Magisk by:

1. Transfer the ZIP file to your Android device
2. Open Magisk Manager
3. Go to the Modules section
4. Click "Install from storage"
5. Select the ZIP file
6. Reboot your device after installation
7. Launch the target game
8. The `dump.cs` file will be created in `/data/data/GamePackageName/files/` directory

Sources: [README.md:20-21](), [README.zh-CN.md:18-19]()

## Compilation Process Internals

```mermaid
flowchart LR
    A["module/build.gradle"] --> B["CMake Build Process"]
    B --> C["Native Libraries (.so files)"]
    C --> D["prepareMagiskFiles Task"]
    D --> E["Magisk Module Structure"]
    E --> F["zip Task"]
    F --> G["Final ZIP Archive"]
    
    A -.-> |"Configures"| B
    C -.-> |"For all architectures"| D
    D -.-> |"Reorganizes libraries"| E
    E -.-> |"Includes module.prop"| F
    G -.-> |"In 'out' directory"| H["zygisk-il2cppdumper-[version]-release.zip"]
```

Sources: [module/build.gradle:36-107](), [module/src/main/cpp/CMakeLists.txt:36-46]()

The build process compiles native libraries for multiple Android architectures:
- arm64-v8a (AArch64)
- armeabi-v7a (ARM)
- x86
- x86_64

The native libraries are then packaged into the Zygisk module format, which places them in the `zygisk` directory within the module ZIP structure, making them available to the Zygisk framework when the module is loaded.

---

# Page: Customizing the Target Game

# Customizing the Target Game

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [module/src/main/cpp/game.h](module/src/main/cpp/game.h)

</details>



This document explains how to configure Zygisk-Il2CppDumper to target a specific Unity game. The tool requires you to specify a game's package name in order to identify and attach to the correct process. For information about building the module after setting the target game, see [Building the Module](#5).

## Understanding Game Package Names

A package name (also called application ID) uniquely identifies each Android application. For Zygisk-Il2CppDumper to work properly, you must configure it with the exact package name of the Unity game you want to analyze.

### Package Name Format

Android package names typically follow a reversed domain name pattern:
- Format: `com.companyname.appname`
- Examples: `com.mihoyo.genshinimpact`, `com.innersloth.spacemafia`

### Finding a Game's Package Name

There are several methods to determine a game's package name:

1. **From Google Play Store URL**
   - Open the game's page on Google Play Store
   - The URL contains the package name: `https://play.google.com/store/apps/details?id=com.game.packagename`

2. **Using Package Manager on Android**
   ```bash
   adb shell pm list packages | grep keyword
   ```

3. **From installed apps on device**
   - On Android, go to Settings → Apps → [Game Name] → Advanced → Package name

```mermaid
flowchart TD
    A["Google Play URL"] -->|"Extract id parameter"| D["Package Name"]
    B["ADB Command"] -->|"pm list packages"| D
    C["Settings App"] -->|"App info → Advanced"| D
    D -->|"Configure in"| E["Zygisk-Il2CppDumper"]
```

Sources: [README.md:14-15](), [README.zh-CN.md:11-12]()

## Configuration Methods

You can specify the target game package name using one of two methods:

### 1. GitHub Actions Method

This approach allows you to build the module without setting up a local development environment:

1. Fork the Zygisk-Il2CppDumper repository
2. Navigate to the Actions tab in your forked repository
3. Select the "Build" workflow from the left sidebar
4. Click "Run workflow" above the list of workflow runs
5. Enter the target game's package name in the input field
6. Click "Run workflow" to start the build process
7. Once complete, download the generated module ZIP file

```mermaid
sequenceDiagram
    actor User
    participant GitHub as "GitHub Actions"
    participant Repo as "Forked Repository"
    participant Build as "Build Workflow"
    participant Module as "Module ZIP"
    
    User->>Repo: Fork repository
    User->>GitHub: Navigate to Actions tab
    User->>Build: Select "Build" workflow
    User->>Build: Input game package name
    User->>Build: Run workflow
    Build->>GitHub: Execute build process
    Build->>Module: Generate module ZIP
    User->>Module: Download
```

Sources: [README.md:9-15](), [README.zh-CN.md:7-13]()

### 2. Manual Editing Method

For more control or to make multiple builds with different configurations:

1. Clone or download the repository source code
2. Open the `game.h` file located at `module/src/main/cpp/game.h`
3. Modify the `GamePackageName` macro with your target game's package name:
   ```cpp
   #define GamePackageName "com.game.packagename"
   ```
4. Build the module using Android Studio or Gradle

```mermaid
flowchart LR
    A["Clone Repository"] --> B["Edit game.h"]
    B --> C["Define GamePackageName"]
    C --> D["Build Module"]
    D --> E["Install Module"]
    
    subgraph "Configuration Process"
    B
    C
    end
```

Sources: [game.h:8](), [README.md:17-19](), [README.zh-CN.md:15-17]()

## How Package Name Targeting Works

The specified package name is used by the Zygisk module to determine which application processes to inject into. When Android launches an application, the Zygisk framework allows modules to hook into the process creation. Zygisk-Il2CppDumper checks if the package name of the launching application matches the configured target, and only activates its functionality for that specific game.

```mermaid
flowchart TD
    A["Android System"] --> B["Zygote Process"]
    B --> C["App Process Creation"]
    C --> D{"Is Package Name\nMatching?"}
    D -->|"Yes"| E["Inject Il2CppDumper"]
    D -->|"No"| F["Skip Injection"]
    E --> G["Dump IL2CPP Metadata"]
    G --> H["Generate dump.cs"]
    
    subgraph "Package Name Checking"
    D
    end
    
    subgraph "Only for Target Game"
    E
    G
    H
    end
```

## Package Name Configuration in Code

The system architecture uses the package name in the following way:

```mermaid
classDiagram
    class GameConfiguration {
        +GamePackageName: string
    }
    
    class ZygiskModule {
        +preAppSpecialize(appInfo)
        -isTargetApplication(packageName): bool
    }
    
    class InjectionSystem {
        +injectIntoProcess()
        +dumpMetadata()
    }
    
    GameConfiguration --> ZygiskModule: uses
    ZygiskModule --> InjectionSystem: activates only for target
```

The `GamePackageName` defined in `game.h` is a preprocessor macro that's compiled into the module. When the Zygisk module runs, it compares this value with the package name of each launched application. When a match is found, the module activates and begins the IL2CPP dumping process specifically for that game.

Sources: [game.h:8](), [README.md:20-21](), [README.zh-CN.md:18-19]()

## Troubleshooting

If the dumper isn't producing output when you run your target game, check the following:

1. **Verify the package name is correct**
   - Double-check for typos or case sensitivity issues
   - Confirm the game uses IL2CPP (not all Unity games do)

2. **Check module installation**
   - Ensure Zygisk is properly enabled in Magisk settings
   - Verify the module is listed as active in Magisk

3. **Look for the output file**
   - Check `/data/data/[GamePackageName]/files/dump.cs` 
   - You may need root access to browse this directory

If the game is protected or uses a unique IL2CPP implementation, additional customization beyond changing the package name might be required.

---

# Page: Installation and Usage

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



This document provides step-by-step instructions for installing and using the Zygisk-Il2CppDumper module to extract IL2CPP metadata from Unity games at runtime. For detailed information about building the module from source, see [Building the Module](#5).

## Prerequisites

Before installation, ensure you have:

1. A device with Magisk v24 or later installed
2. Zygisk enabled in Magisk settings

Sources: [README.md:7]()

## Building the Module

There are two methods to build the Zygisk-Il2CppDumper module:

### GitHub Actions Method

This is the simplest method that requires no local development environment:

1. Fork the Zygisk-Il2CppDumper repository
2. Go to the **Actions** tab in your forked repository
3. In the left sidebar, click the **Build** workflow
4. Above the list of workflow runs, select **Run workflow**
5. Input the target game package name and click **Run workflow**
6. Wait for the action to complete and download the artifact

Sources: [README.md:8-15]()

### Android Studio Method

For developers who prefer to build locally:

1. Clone the Zygisk-Il2CppDumper repository
2. Edit `game.h`, modifying `GamePackageName` to your target game's package name
3. Use Android Studio to run the gradle task `:module:assembleRelease`
4. The zip package will be generated in the `out` folder

Sources: [README.md:16-19]()

## Installing in Magisk

Once you have the module zip file:

1. Open Magisk Manager
2. Go to the Modules section
3. Click "Install from storage" button
4. Navigate to and select the Zygisk-Il2CppDumper module zip file
5. Reboot your device after installation
6. Verify successful installation by checking that the module appears as "Active" in the Magisk Modules list

Sources: [README.md:20]()

## Installation and Usage Workflow

```mermaid
flowchart TD
    Prerequisites["Prerequisites: 
    Magisk v24+ with Zygisk"] --> BuildMethod{"Select Build Method"}
    
    BuildMethod -->|"GitHub Actions"| GitHubBuild["1. Fork Repository
    2. Run Build Workflow
    3. Input GamePackageName
    4. Download Module ZIP"]
    
    BuildMethod -->|"Android Studio"| LocalBuild["1. Clone Repository
    2. Edit game.h
    3. Run module:assembleRelease
    4. Get ZIP from out/ folder"]
    
    GitHubBuild --> MagiskInstall["Install in Magisk Manager"]
    
    LocalBuild --> MagiskInstall
    
    MagiskInstall --> RunGame["Run Target Game
    (Defined in game.h)"]
    
    RunGame --> DumpGenerated["dump.cs Generated in
    /data/data/GamePackageName/files/"]
    
    DumpGenerated --> UseData["Extract and Use
    Dumped Metadata"]
```

Sources: [README.md:6-21]()

## Running the Dumper

The dumper runs automatically when the target game is launched:

1. Make sure the module is enabled in Magisk
2. Launch the target game
3. Allow the game to initialize (typically just reaching the main menu is sufficient)
4. The dumping process runs in the background with no visible interface

Sources: [README.md:21]()

## Module Runtime Process

```mermaid
flowchart LR
    TargetGame["Target Game Process"] --> ZygiskModule["Zygisk Module
    (MyModule class)"]
    
    ZygiskModule --> HackThread["hack_thread
    (thread creation)"]
    
    HackThread --> Il2cppAPI["il2cpp_api_init()
    (Initialize IL2CPP API)"]
    
    Il2cppAPI --> Il2cppDump["il2cpp_dump()
    (Extract Metadata)"]
    
    Il2cppDump --> DumpCs["Write dump.cs to
    /data/data/GamePackageName/files/"]
```

Sources: System diagrams in the prompt

## Locating and Using the Dumped Data

After running the target game:

1. The `dump.cs` file will be generated in `/data/data/GamePackageName/files/` directory
2. You can extract this file using either:
   - A root explorer file manager app
   - ADB (Android Debug Bridge) with the following commands:
     ```
     adb shell
     su
     cp /data/data/GamePackageName/files/dump.cs /sdcard/
     exit
     exit
     adb pull /sdcard/dump.cs
     ```
3. The dump.cs file contains C# class definitions that represent the IL2CPP metadata from the game, including:
   - Class hierarchies
   - Method signatures
   - Field definitions
   - Property information

Sources: [README.md:21]()

## Module Component Interaction

```mermaid
flowchart TD
    MagiskModule["Magisk Module Installation"] --> ZygiskModule["zygisk-module.so
    (Native Library)"]
    
    ZygiskModule --> ModuleBase["ModuleBase
    (Zygisk API Interface)"]
    
    ModuleBase --> MyModule["MyModule Class
    (Implementation)"]
    
    MyModule --> PreAppSpecialize["preAppSpecialize()
    (Package Detection)"]
    
    PreAppSpecialize --> GameH["game.h
    GamePackageName"]
    
    MyModule --> HackPrepare["hack_prepare()
    (Architecture Handling)"]
    
    HackPrepare --> HackStart["hack_start()
    (Initialize Dumping)"]
    
    HackStart --> Il2cppApiInit["il2cpp_api_init()
    (Access IL2CPP Runtime)"]
    
    Il2cppApiInit --> Il2cppDump["il2cpp_dump()
    (Extract Metadata)"]
    
    Il2cppDump --> DumpFile["dump.cs
    (Output File)"]
```

Sources: System diagrams in the prompt

## Troubleshooting

If the `dump.cs` file is not generated after running the game:

1. Verify the module is active in Magisk
2. Confirm you've specified the correct package name for the target game
3. Check that the game uses IL2CPP (not all Unity games do)
4. Try allowing the game to run longer before checking for the output file
5. Check Magisk logs for any module-related errors

---

# Page: Magisk Installation

# Magisk Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



This document provides detailed instructions for installing the Zygisk-Il2CppDumper module via Magisk Manager after you have built it. For instructions on building the module, see [Building the Module](#5). For information about using the dumped data after installation, see [Using the Dumped Data](#6.2).

## Prerequisites

Before proceeding with installation, ensure you have:

1. Magisk v24 or later installed on your device
2. Zygisk enabled in Magisk settings
3. A built Zygisk-Il2CppDumper module ZIP file (from GitHub Actions or Android Studio)

Sources: [README.md:1-7](), [README.md:6-20]()

## Installation Process

```mermaid
flowchart TD
    A["Built Module ZIP File"] --> B["Open Magisk Manager"]
    B --> C["Navigate to Modules Section"]
    C --> D["Tap Install from Storage"]
    D --> E["Select Module ZIP File"]
    E --> F["Confirm Installation"]
    F --> G["Reboot Device"]
    G --> H["Launch Target Game"]
    H --> I["Verify dump.cs File Creation"]
    
    style A stroke-width:2px
    style G stroke-width:2px
    style I stroke-width:2px
```

Follow these steps to install the Zygisk-Il2CppDumper module:

1. **Open Magisk Manager** on your device
2. **Navigate to the Modules section** in Magisk Manager
3. **Tap "Install from storage"** button
4. **Browse** to the location of your built module ZIP file
5. **Select the module ZIP file** to begin installation
6. **Confirm installation** when prompted
7. **Reboot your device** to activate the module

Sources: [README.md:20]()

## Module Integration with Magisk

```mermaid
graph TD
    subgraph "Magisk System"
        A["Magisk Manager"] --> B["Zygisk Framework"]
        B --> C["Zygote Process"]
    end
    
    subgraph "Zygisk-Il2CppDumper"
        D["module.prop"] --> E["MyModule Class"]
        E --> F["preAppSpecialize()"]
        F --> G["preSpecialize()"]
        G --> H["hack_prepare() & hack_start()"]
    end
    
    C --> J["Target Game Process"]
    H --> J
    J --> K["Il2Cpp Runtime"]
    K --> L["dump.cs File Creation"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style E stroke-width:2px
    style H stroke-width:2px
    style L stroke-width:2px
```

The diagram above illustrates how the installed module integrates with Magisk and interacts with the target game process. Magisk loads the module through Zygisk, which then injects into the target game process to extract IL2CPP metadata.

Sources: [README.md:1-7](), [README.md:20-21]()

## Verification

After installation and reboot, the module is automatically activated when the target game is launched. To verify successful installation and operation:

1. Launch the target game (specified in `game.h` during the build process)
2. Wait for the game to load completely
3. Check for the creation of `dump.cs` file in the following location:
   ```
   /data/data/GamePackageName/files/dump.cs
   ```
4. If the file exists, the module has successfully installed and executed

If the `dump.cs` file is not generated, refer to the troubleshooting section below.

Sources: [README.md:21]()

## Installation Configuration Table

| Component | Value | Description |
|-----------|-------|-------------|
| Magisk Version | ≥ v24 | Minimum required version for Zygisk support |
| Zygisk | Enabled | Must be enabled in Magisk settings |
| Target Package | As specified in `game.h` | Package name of the game to dump |
| Output File | `/data/data/GamePackageName/files/dump.cs` | Location of generated dump file |
| Permissions | Root required | Needed to access protected directories |

Sources: [README.md:6-7](), [README.md:21]()

## Troubleshooting

If you encounter issues during or after installation:

1. **Module not appearing in Magisk**
   - Ensure the ZIP file was correctly built
   - Try re-downloading or rebuilding the module

2. **Module installed but no dump.cs file generated**
   - Verify that Zygisk is enabled in Magisk settings
   - Confirm that the correct package name was specified during build
   - Check the target game version is compatible
   - Ensure you have storage permissions for the target application

3. **Game crashes after module installation**
   - The module might be incompatible with the specific game version
   - Try rebuilding the module with updated source code

Sources: [README.md:6-21]()

## Module Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Magisk as "Magisk Manager"
    participant Zygisk as "Zygisk Framework"
    participant Game as "Target Game Process"
    participant Il2Cpp as "IL2CPP Runtime"
    participant FileSystem as "File System"

    User->>Magisk: Install module ZIP
    Magisk->>Magisk: Extract module files
    Magisk->>User: Request reboot
    User->>Magisk: Reboot device
    Magisk->>Zygisk: Load modules on startup
    User->>Game: Launch target game
    Zygisk->>Game: Inject "preSpecialize()" hook
    Game->>Il2Cpp: Load libil2cpp.so
    Il2Cpp->>Il2Cpp: Initialize runtime
    Game->>Il2Cpp: Execute "hack_thread"
    Il2Cpp->>Il2Cpp: Extract metadata
    Il2Cpp->>FileSystem: Generate dump.cs
    FileSystem->>FileSystem: Write to /data/data/GamePackageName/files/
    User->>FileSystem: Verify dump.cs exists
```

This sequence diagram illustrates the complete process from module installation to successful IL2CPP metadata extraction and dump file creation.

Sources: [README.md:6-21]()

## Additional Notes

- The module only targets the specific game package defined during the build process
- Each time you want to dump a different game, you need to rebuild the module with the new package name
- The module operates silently without any user interface - check for the dump.cs file to confirm operation
- The module leverages Zygisk to inject into the target process early in its lifecycle, allowing it to bypass many protection mechanisms

Sources: [README.md:2](), [README.md:21]()

---

# Page: Using the Dumped Data

# Using the Dumped Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [module/src/main/cpp/il2cpp_dump.cpp](module/src/main/cpp/il2cpp_dump.cpp)

</details>



This document explains how to work with the `dump.cs` file generated by Zygisk-Il2CppDumper. It covers where to find the dump file, understanding its structure and contents, and provides practical guidance on how to use this information for analysis and reverse engineering purposes. For information about installing the module and initial setup, see [Installation and Usage](#6).

## Locating the Dump File

After successfully installing the Zygisk module and running the target game, the dumper automatically generates a file named `dump.cs` in the game's private data directory.

```
/data/data/GamePackageName/files/dump.cs
```

Where `GamePackageName` is the package name of the target Unity game that you specified when building the module.

Sources: [module/src/main/cpp/il2cpp_dump.cpp:420-421](), [README.md:21]()

## Understanding the dump.cs Structure

The `dump.cs` file contains a C# representation of the game's IL2CPP metadata, including classes, methods, fields, and properties. This provides a comprehensive view of the game's structure that would otherwise be difficult to obtain due to IL2CPP compilation.

### Overview of File Format

```mermaid
graph TD
    subgraph "dump.cs File Structure"
        A["Image List"] --> B["Class Definitions"]
        B --> C["Fields Declaration"]
        B --> D["Properties Declaration"]
        B --> E["Methods Declaration"]
    end
    
    subgraph "Method Information"
        F["RVA (Relative Virtual Address)"] --> E
        G["VA (Virtual Address)"] --> E
        H["Method Modifiers"] --> E
        I["Return Type"] --> E
        J["Parameters"] --> E
    end
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:346-428]()

### Images Section

The file begins with a list of all loaded IL2CPP assemblies (images), providing a high-level overview of the game's components:

```
// Image 0: UnityEngine.CoreModule.dll
// Image 1: Assembly-CSharp.dll
// Image 2: DOTween.dll
...
```

Each DLL represents a different part of the game:
- `Assembly-CSharp.dll` generally contains the main game code
- Unity engine modules (like `UnityEngine.CoreModule.dll`) contain engine functionality
- Third-party libraries are also listed separately

Sources: [module/src/main/cpp/il2cpp_dump.cpp:351-355]()

### Class Definitions

After the images list, each class is defined with its full namespace, access modifiers, inheritance hierarchy, and contents:

```
// Namespace: GameNamespace
public class PlayerController : MonoBehaviour
{
    // Fields
    private float moveSpeed; // 0x18
    public bool isJumping; // 0x1c
    
    // Properties
    public int Health { get; set; }
    
    // Methods
    // RVA: 0x1234567 VA: 0x7FEDCBA
    public void Update() { }
}
```

Key elements include:
- Namespace information
- Class visibility (public, private, etc.)
- Inheritance relationships
- Content sections (fields, properties, methods)

Sources: [module/src/main/cpp/il2cpp_dump.cpp:249-323]()

## Working with the Dumped Data

### Anatomy of Dumped Elements

#### Fields

Fields include:
- Access modifiers (public, private, protected, internal)
- Static/readonly status
- Type information
- Memory offset (as a hexadecimal value)

```mermaid
classDiagram
    class "Field Declaration" {
        +Access Modifier
        +Static/Readonly Modifiers
        +Type
        +Name
        +Memory Offset
    }
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:197-247]()

#### Methods

Methods include:
- RVA (Relative Virtual Address) - offset from IL2CPP library base
- VA (Virtual Address) - absolute memory address
- Access and function modifiers
- Return type
- Parameter list with types and parameter modifiers (ref, out, in)

```mermaid
classDiagram
    class "Method Declaration" {
        +RVA (Relative Virtual Address)
        +VA (Virtual Address)
        +Access Modifiers
        +Return Type
        +Name
        +Parameters
    }
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:95-156]()

#### Properties

Properties include:
- Access modifiers
- Type
- Name
- Access methods (get, set)

```mermaid
classDiagram
    class "Property Declaration" {
        +Access Modifier
        +Type
        +Name
        +Accessor Methods
    }
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:158-195]()

## Practical Applications

### Reconstructing the Game's Architecture

The dump.cs file provides a comprehensive map of the game's architecture, which can be used to:

1. Understand how different game systems interact
2. Identify key classes and functionality
3. Locate important game logic

```mermaid
flowchart TD
    A["dump.cs"] --> B["Identify Key Classes"]
    B --> C["Map Relationships Between Classes"]
    C --> D["Reconstruct Game Architecture"]
    D --> E["Target Specific Systems for Analysis"]
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:346-428]()

### Memory Analysis

The Virtual Addresses (VA) provided in method declarations can be used for runtime analysis:

```mermaid
flowchart LR
    A["Method VA from dump.cs"] --> B["Locate Method in Memory"]
    B --> C["Analyze/Modify Method at Runtime"]
    
    D["Field Offset from dump.cs"] --> E["Calculate Field Memory Address"]
    E --> F["Read/Modify Field Values"]
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:101-105]()

### Integration with Other Tools

The dumped data works well with other reverse engineering tools:

1. **Decompilers/Disassemblers**: Use the VAs to locate specific methods in disassembled code
2. **Memory Editors**: Use field offsets to locate and modify values
3. **Code Injection Tools**: Use the architectural understanding to implement modifications

## Best Practices

### Organizing Large Dumps

For games with extensive code bases, the dump.cs file can be very large. Consider:

1. Splitting the file into multiple parts based on namespaces or functionality
2. Using code editors with good navigation features (like Visual Studio with "Go to Definition")
3. Generating documentation from the dump to create a more navigable reference

### Finding Important Code

To identify key functionality in a large dump:

1. Start with `MonoBehaviour` classes, which often contain core game logic
2. Look for descriptive class and method names
3. Focus on public methods and properties first
4. Pay attention to the inheritance hierarchy

### Converting Memory Addresses

To use the addresses from the dump for memory analysis:

1. For methods: Use the VA directly to locate the code in memory
2. For fields: Calculate the instance address + field offset
3. For static fields: The offset is relative to the class's static fields storage

## Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Obfuscated names in dump | Look for patterns in naming or focus on non-obfuscated Unity classes |
| Can't locate fields in memory | Verify the base address of the instance and account for any runtime memory layout changes |
| Method addresses don't match runtime | Check if the game uses ASLR (Address Space Layout Randomization) which may require calculating offsets dynamically |
| Incomplete dump | Ensure the game has fully initialized before the dump is generated |

Sources: [module/src/main/cpp/il2cpp_dump.cpp:419-428]()

## Tools for Working with dump.cs

Several tools can enhance your workflow when working with the dumped data:

1. **Visual Studio/VS Code**: For navigating and understanding the C# class structure
2. **IL2CPP Resolver**: For mapping addresses between dump and runtime memory
3. **Memory editing tools**: For modifying values identified in the dump
4. **Graph visualization software**: For mapping class relationships and dependencies

## Comparison with Other Dumping Methods

Unlike static IL2CPP dumping which requires extracting and processing the game's APK files, Zygisk-Il2CppDumper works at runtime, offering several advantages:

| Feature | Zygisk-Il2CppDumper | Static Dumpers |
|---------|---------------------|----------------|
| Bypasses encryption | Yes | Limited |
| Handles obfuscation | Better | Limited |
| Shows runtime addresses | Yes | No |
| Works without APK extraction | Yes | No |
| Provides actual memory offsets | Yes | Sometimes |

Sources: [README.md:2]()

The runtime approach of Zygisk-Il2CppDumper makes it particularly valuable for games with sophisticated protection mechanisms that might prevent static analysis.