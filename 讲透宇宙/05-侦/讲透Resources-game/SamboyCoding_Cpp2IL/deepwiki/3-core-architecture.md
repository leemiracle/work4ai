<!-- source: DeepWiki mcp.deepwiki.com · repo SamboyCoding/Cpp2IL · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cpp2IL.Core/Cpp2IlApi.cs](Cpp2IL.Core/Cpp2IlApi.cs)
- [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs](Cpp2IL.Core/Cpp2IlRuntimeArgs.cs)
- [Cpp2IL.Core/Extensions/MiscExtensions.cs](Cpp2IL.Core/Extensions/MiscExtensions.cs)
- [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/AssemblyAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/AssemblyAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/HasCustomAttributes.cs](Cpp2IL.Core/Model/Contexts/HasCustomAttributes.cs)
- [Cpp2IL.Core/Utils/MiscUtils.cs](Cpp2IL.Core/Utils/MiscUtils.cs)
- [Cpp2IL/CommandLineArgs.cs](Cpp2IL/CommandLineArgs.cs)
- [Cpp2IL/Program.cs](Cpp2IL/Program.cs)
- [LibCpp2IL/LibCpp2IlMain.cs](LibCpp2IL/LibCpp2IlMain.cs)
- [README.md](README.md)

</details>



## Purpose and Scope

This document explains the core architecture of Cpp2IL, focusing on the fundamental components that enable it to analyze IL2CPP-compiled game code and reconstruct the original .NET assemblies. We cover the main API interface, the context hierarchy system, and how these components interact with the IL2CPP binary and metadata parsers.

For information about how the processing layers analyze code after initial parsing, see [Processing Layers](#6). For details on generating output files from the analysis, see [Output Formats](#7).

## System Overview

Cpp2IL's architecture follows a hierarchical pattern where IL2CPP-compiled binaries and metadata are processed through several layers to reconstruct the original .NET code structure. The system bridges the gap between raw machine code/metadata and a structured .NET model.

```mermaid
graph TD
    A["Cpp2IlApi"] --> B["LibCpp2IL"]
    A --> C["ApplicationAnalysisContext"]
    B --> D["Il2CppMetadata"]
    B --> E["Il2CppBinary"]
    E --> F["Platform-Specific Binary Parsers"]
    F --> G["PE (Windows)"]
    F --> H["ELF (Linux/Android)"]
    F --> I["Mach-O (macOS/iOS)"]
    F --> J["NSO (Nintendo Switch)"]
    F --> K["WASM (WebAssembly)"]
    C --> L["AssemblyAnalysisContext"]
    L --> M["TypeAnalysisContext"]
    M --> N["MethodAnalysisContext"]
    M --> O["FieldAnalysisContext"]
    M --> P["PropertyAnalysisContext"]
    M --> Q["EventAnalysisContext"]
    N --> R["ISIL (Instruction Set Independent Language)"]
```

Sources:
- [Cpp2IL.Core/Cpp2IlApi.cs:19-21]()
- [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:23-58]()

## Core API Interface

The `Cpp2IlApi` class serves as the primary entry point for initializing and using Cpp2IL functionality. It manages the current application state and provides methods for loading and processing IL2CPP binaries.

```mermaid
classDiagram
    class Cpp2IlApi {
        +CurrentAppContext: ApplicationAnalysisContext
        +RuntimeOptions: Cpp2IlRuntimeArgs
        +Init(pluginsDir: string)
        +DetermineUnityVersion(unityPlayerPath, gameDataPath)
        +ConfigureLib(allowUserToInputAddresses)
        +InitializeLibCpp2Il(assemblyPath, metadataPath, unityVersion)
        +ResetInternalState()
    }
```

Key methods include:
- `Init`: Initializes the API and loads plugins via `Cpp2IlPluginManager` [Cpp2IL.Core/Cpp2IlApi.cs:28-32]().
- `DetermineUnityVersion`: Attempts to identify the Unity version from binaries by calling into `LibCpp2IlMain` [Cpp2IL.Core/Cpp2IlApi.cs:34-35]().
- `InitializeLibCpp2Il`: Loads and initializes the IL2CPP binary and metadata, then triggers `OnLibInitialized` to create the application model [Cpp2IL.Core/Cpp2IlApi.cs:80-102]().
- `ResetInternalState`: Clears all loaded data and state, including `SharedState`, `MiscUtils`, and `AsmResolverUtils` [Cpp2IL.Core/Cpp2IlApi.cs:136-145]().

For details, see [Cpp2IL API](#3.1).

Sources:
- [Cpp2IL.Core/Cpp2IlApi.cs:19-176]()

## Initialization Flow

The following sequence diagram illustrates how Cpp2IL initializes and sets up its analysis environment, bridging the "Natural Language Space" (files on disk) to the "Code Entity Space" (Context objects).

```mermaid
sequenceDiagram
    participant Program as "Program.cs"
    participant Api as "Cpp2IlApi"
    participant Lib as "LibCpp2IlMain"
    participant AppCtx as "ApplicationAnalysisContext"
    
    Program->>Api: "InitializeLibCpp2Il(assemblyPath, metadataPath, unityVersion)"
    Api->>Api: "ConfigureLib()"
    Api->>Lib: "LoadFromFileAsContext(assemblyPath, metadataPath, unityVersion)"
    Lib-->>Api: "LibCpp2IlContext"
    Api->>Api: "OnLibInitialized(libContext)"
    Api->>AppCtx: "new ApplicationAnalysisContext(libContext)"
    AppCtx->>AppCtx: "Populate Assemblies & MethodsByAddress"
    Api-->>Program: "CurrentAppContext initialized"
```

Sources:
- [Cpp2IL/Program.cs:81-96]()
- [Cpp2IL.Core/Cpp2IlApi.cs:80-134]()
- [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:108-139]()

## Context Hierarchy

Cpp2IL uses a hierarchy of context objects to represent the IL2CPP application structure. This provides a type-safe, navigable representation that closely resembles the original .NET structure.

For a deep dive into the context types and their resolution logic, see [Analysis Context System](#3.2).

### Analysis Context Hierarchy

The hierarchy mirrors the structure of a managed application, starting from the `ApplicationAnalysisContext` down to individual parameters.

```mermaid
classDiagram
    class ApplicationAnalysisContext {
        +Binary: Il2CppBinary
        +Metadata: Il2CppMetadata
        +InstructionSet: Cpp2IlInstructionSet
        +Assemblies: List~AssemblyAnalysisContext~
        +MethodsByAddress: Dictionary~ulong, List~MethodAnalysisContext~~
        +ResolveContextForType(typeDef)
    }
    
    class AssemblyAnalysisContext {
        +Definition: Il2CppAssemblyDefinition
        +Types: List~TypeAnalysisContext~
        +ManifestModule: ModuleAnalysisContext
    }
    
    class TypeAnalysisContext {
        +Definition: Il2CppTypeDefinition
        +Methods: List~MethodAnalysisContext~
        +Fields: List~FieldAnalysisContext~
    }
    
    class MethodAnalysisContext {
        +UnderlyingPointer: ulong
        +Parameters: List~ParameterAnalysisContext~
    }
    
    ApplicationAnalysisContext "1" --> "*" AssemblyAnalysisContext
    AssemblyAnalysisContext "1" --> "*" TypeAnalysisContext
    TypeAnalysisContext "1" --> "*" MethodAnalysisContext
```

Sources:
- [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:23-95]()
- [Cpp2IL.Core/Model/Contexts/AssemblyAnalysisContext.cs:15-47]()
- [Cpp2IL.Core/Model/Contexts/HasCustomAttributes.cs:18-53]()

### Injected and Specialized Contexts

Cpp2IL supports specialized contexts for metadata that isn't a direct 1:1 mapping of a simple type definition, or for data injected during analysis.

- **Custom Attributes**: Handled via `HasCustomAttributes`, which manages the transition between pre-v29 generator functions and v29+ metadata blobs [Cpp2IL.Core/Model/Contexts/HasCustomAttributes.cs:18-53]().
- **Generic Instantiation**: Handled via `ConcreteGenericMethodAnalysisContext` for specific instantiations of generic methods [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:89]().
- **System Types**: The `SystemTypesContext` provides quick access to core types like `System.Object` or `System.String` [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:58]().

Sources:
- [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:144-188]()
- [Cpp2IL.Core/Model/Contexts/HasCustomAttributes.cs:88-150]()

## Method Analysis and Instruction Sets

The `ApplicationAnalysisContext` determines the `InstructionSet` based on the binary's `InstructionSetId` using the `InstructionSetRegistry` [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:114](). This architecture allows Cpp2IL to support multiple CPU architectures (x86, ARM, WASM) through a unified interface.

The system uses this to:
- Detect function boundaries and starts via `MiscUtils.InitFunctionStarts` [Cpp2IL.Core/Utils/MiscUtils.cs:144-153]().
- Resolve pointers for methods, including concrete generics [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:144-158]().
- Execute analysis in parallel or serial modes via `MiscUtils.ExecuteParallel` [Cpp2IL.Core/Utils/MiscUtils.cs:212-232]().

For details on the API and execution models, see [Cpp2IL API](#3.1).

Sources:
- [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:111-122]()
- [Cpp2IL.Core/Utils/MiscUtils.cs:156-202]()

## Summary

The core architecture of Cpp2IL provides a robust foundation for IL2CPP reverse engineering through:

1. A comprehensive API interface (`Cpp2IlApi`) for lifecycle management [Cpp2IL.Core/Cpp2IlApi.cs:19]().
2. A hierarchical context system (`ApplicationAnalysisContext` and children) for representing application structure [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:23]().
3. A flexible custom attribute system that adapts to IL2CPP version changes [Cpp2IL.Core/Model/Contexts/HasCustomAttributes.cs:94-105]().
4. Architecture-independent analysis abstraction via the `InstructionSet` system [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:53]().

---

