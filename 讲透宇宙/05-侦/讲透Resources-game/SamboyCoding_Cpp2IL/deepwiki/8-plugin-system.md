<!-- source: DeepWiki mcp.deepwiki.com · repo SamboyCoding/Cpp2IL · page 8 Plugin System · fetched 2026-11-16 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cpp2IL.Core/Api/Cpp2IlPlugin.cs](Cpp2IL.Core/Api/Cpp2IlPlugin.cs)
- [Cpp2IL.Core/Attributes/RegisterCpp2IlPluginAttribute.cs](Cpp2IL.Core/Attributes/RegisterCpp2IlPluginAttribute.cs)
- [Cpp2IL.Core/Cpp2IlCorePlugin.cs](Cpp2IL.Core/Cpp2IlCorePlugin.cs)
- [Cpp2IL.Core/Cpp2IlPluginManager.cs](Cpp2IL.Core/Cpp2IlPluginManager.cs)
- [Cpp2IL.Core/OutputFormats/WasmNameSectionOutputFormat.cs](Cpp2IL.Core/OutputFormats/WasmNameSectionOutputFormat.cs)
- [Cpp2IL.Plugin.Mfuscator/SortedCollection.cs](Cpp2IL.Plugin.Mfuscator/SortedCollection.cs)
- [LibCpp2IL/LibCpp2IlContextBuilder.cs](LibCpp2IL/LibCpp2IlContextBuilder.cs)

</details>



## Purpose and Scope

This document describes the Plugin System of Cpp2IL, which allows developers to extend the functionality of the core application without modifying its source code. The Plugin System enables the addition of new output formats, support for additional binary formats, and enhancements to the analysis process through a modular architecture.

## Overview

The Cpp2IL Plugin System is managed by the `Cpp2IlPluginManager`, which handles the discovery, instantiation, and lifecycle of plugins. Plugins are loaded at runtime from a designated directory and can register for various hooks, such as handling custom game paths or providing fallback logic for binary registration.

Title: Plugin System Overview
```mermaid
flowchart TB
    subgraph "Core Framework [Cpp2IL.Core]"
        Manager["Cpp2IlPluginManager"]
        Base["Cpp2IlPlugin (Base Class)"]
        Args["Cpp2IlRuntimeArgs"]
    end

    subgraph "Plugin Discovery"
        Attr["RegisterCpp2IlPluginAttribute"]
        LoadDir["LoadFromDirectory()"]
        Init["InitAll()"]
    end

    subgraph "Extension Points"
        BinaryReg["LibCpp2IlBinaryRegistry"]
        PathHandler["HandleGamePath()"]
        Fallback["OnRegistrationStructLocationFailure"]
        Fixup["MetadataFixupFuncs"]
    end

    Manager --> LoadDir
    LoadDir --> Attr
    Attr --> Init
    Init --> Base
    Base --> PathHandler
    Base --> BinaryReg
    Base --> Fallback
    Base --> Fixup
```

Sources: [Cpp2IL.Core/Cpp2IlPluginManager.cs:14-110](), [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:8-69]()

## Plugin Architecture

Plugins in Cpp2IL are implemented as separate .NET assemblies. The system uses assembly-level attributes to identify plugin entry points, allowing the `Cpp2IlPluginManager` to instantiate them via reflection.

### Plugin Loading Mechanism

The `Cpp2IlPluginManager` performs two main phases:
1.  **Loading**: `LoadFromDirectory` enumerates `.dll` files in a folder and loads them into the current `AppDomain` using `Assembly.LoadFrom` [Cpp2IL.Core/Cpp2IlPluginManager.cs:21-36]().
2.  **Initialization**: `InitAll` scans all loaded assemblies for the `RegisterCpp2IlPluginAttribute` [Cpp2IL.Core/Cpp2IlPluginManager.cs:38-50](). It creates instances of the specified `PluginType` [Cpp2IL.Core/Cpp2IlPluginManager.cs:52-66]() and invokes their `OnLoad` method [Cpp2IL.Core/Cpp2IlPluginManager.cs:69-81]().

### The Cpp2IlPlugin Base Class

All plugins must inherit from the `Cpp2IlPlugin` abstract class. This class provides utility methods and defines the lifecycle hooks:

| Member | Description |
| --- | --- |
| `Name` / `Description` | Abstract properties for identification [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:27-28](). |
| `OnLoad()` | Abstract method called during plugin initialization [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:30](). |
| `HandleGamePath()` | Virtual method to intercept and process user-provided paths (e.g., extracting APKs) [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:50](). |
| `RegisterBinaryFormat<T>()` | Helper to register new `Il2CppBinary` parsers into `LibCpp2IlBinaryRegistry` [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:32-33](). |
| `RegisterMetadataFixupFunc()` | Adds a function to `Cpp2IlPluginManager.MetadataFixupFuncs` to repair metadata before parsing [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:38-42](). |
| `GetTemporaryFilePath()` | Manages temporary files that are automatically deleted in `CallOnFinish` [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:19-25](). |

Sources: [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:8-69](), [Cpp2IL.Core/Cpp2IlPluginManager.cs:43-66]()

## Key Extension Points

The plugin system bridges the "Natural Language" requirements of a user (e.g., "Analyze this PS4 PKG") to the "Code Entity" space of Cpp2IL.

### Game Path Handling
When a user provides a path to the CLI, the `Cpp2IlPluginManager.TryProcessGamePath` method iterates through all loaded plugins. If a plugin's `HandleGamePath` returns `true`, the path is considered handled, and the `Cpp2IlRuntimeArgs` are populated with the resulting binary and metadata paths [Cpp2IL.Core/Cpp2IlPluginManager.cs:92-101]().

### Binary Parsing & Fallbacks
Plugins can register handlers for when the core library fails to find the `Il2CppCodeRegistration` or `Il2CppMetadataRegistration` structures. This is done via `RegisterBinaryRegistrationFuncFallbackHandler`, which hooks into the `Il2CppBinary.OnRegistrationStructLocationFailure` event [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:35-36]().

### Metadata Fixups
If a `global-metadata.dat` file is obfuscated or non-standard, plugins can register a `MetadataFixupFunc`. The `LibCpp2IlContextBuilder` will attempt to use these registered functions if the initial metadata read fails [LibCpp2IL/LibCpp2IlContextBuilder.cs:34-53]().

Title: User Intent to Code Entity Mapping
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        UserPath["'Analyze my .apk file'"]
        MissingStruct["'Metadata structures are stripped'"]
        CorruptMeta["'The metadata is obfuscated/corrupt'"]
    end

    subgraph "Code Entity Space"
        HandlePath["Cpp2IlPlugin.HandleGamePath()"]
        RuntimeArgs["Cpp2IlRuntimeArgs"]
        FallbackEvent["Il2CppBinary.OnRegistrationStructLocationFailure"]
        FixupFunc["LibCpp2IlMain.MetadataFixupFunc"]
    end

    UserPath -.-> HandlePath
    HandlePath --> RuntimeArgs
    MissingStruct -.-> FallbackEvent
    CorruptMeta -.-> FixupFunc
```

Sources: [Cpp2IL.Core/Cpp2IlPluginManager.cs:92-101](), [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:35-42](), [LibCpp2IL/LibCpp2IlContextBuilder.cs:34-53]()

## Built-in Plugins

Cpp2IL includes several built-in plugins that provide additional functionality out of the box. The core functionality itself is initialized via a special `Cpp2IlCorePlugin` [Cpp2IL.Core/Cpp2IlCorePlugin.cs:15-72]().

| Plugin | Description |
|--------|-------------|
| **ControlFlowGraph** | Generates DOT files for visualizing method logic. |
| **BuildReport** | Produces a JSON report containing analysis statistics and metadata. |
| **StrippedCodeRegSupport** | Reconstructs `CodeRegistration` using string heuristics when it is missing from the binary. |
| **OrbisPkg** | Enables loading of PlayStation 4/5 PKG files. |
| **Pdb** | Generates Windows PDB symbol files for use in debuggers or decompilers. |
| **Mfuscator** | Support for mfuscator-obfuscated metadata files. |

For details, see [Built-in Plugins](#8.1).

## Creating Custom Plugins

Developing a custom plugin involves implementing the `Cpp2IlPlugin` class and using the `RegisterCpp2IlPlugin` assembly attribute [Cpp2IL.Core/Attributes/RegisterCpp2IlPluginAttribute.cs:8-23](). During `OnLoad`, plugins can register:
- **Output Formats**: Via `OutputFormatRegistry.Register<T>()` [Cpp2IL.Core/Cpp2IlCorePlugin.cs:44-52]().
- **Processing Layers**: Via `ProcessingLayerRegistry.Register<T>()` [Cpp2IL.Core/Cpp2IlCorePlugin.cs:56-61]().
- **Instruction Sets**: Via `InstructionSetRegistry.RegisterInstructionSet<T>()` [Cpp2IL.Core/Cpp2IlCorePlugin.cs:28-36]().
- **Binary Formats**: Via `RegisterBinaryFormat<T>()` [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:32-33]().

For details, see [Creating Custom Plugins](#8.2).

## Integration with Core Systems

The plugin system is tightly integrated with the analysis lifecycle, from path resolution to final cleanup.

Title: Plugin Lifecycle Sequence
```mermaid
sequenceDiagram
    participant Manager as Cpp2IlPluginManager
    participant Plugin as CustomPlugin
    participant Registry as LibCpp2IlBinaryRegistry

    Note over Manager: On Startup
    Manager->>Plugin: OnLoad()
    Plugin->>Registry: RegisterBinaryFormat<T>()
    Note over Manager: During Path Resolution
    Manager->>Plugin: HandleGamePath(path, args)
    Plugin-->>Manager: true (args populated)
    Note over Manager: On Shutdown
    Manager->>Plugin: CallOnFinish()
    Plugin->>Plugin: OnFinish() (Clean Temp Files)
```

Sources: [Cpp2IL.Core/Cpp2IlPluginManager.cs:69-81](), [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:50-61](), [Cpp2IL.Core/Cpp2IlPluginManager.cs:103-109]()

---

