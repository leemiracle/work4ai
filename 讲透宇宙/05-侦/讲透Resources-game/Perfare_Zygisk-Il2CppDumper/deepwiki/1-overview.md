<!-- source: DeepWiki mcp.deepwiki.com · repo Perfare/Zygisk-Il2CppDumper · page 1 Overview · fetched 2026-11-16 -->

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

