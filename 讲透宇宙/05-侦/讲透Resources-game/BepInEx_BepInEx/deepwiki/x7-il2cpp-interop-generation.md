<!-- source: DeepWiki mcp.deepwiki.com · repo BepInEx/BepInEx · extra page IL2CPP Interop Generation · fetched 2026-11-16 -->

# IL2CPP Interop Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.AsmToCecilConverter.cs](Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.AsmToCecilConverter.cs)
- [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs](Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs)
- [nuget.config](nuget.config)

</details>



This document covers the interop assembly generation process for IL2CPP games. This is the multi-stage pipeline that transforms native IL2CPP binaries and metadata into managed assemblies that plugins can reference and use.

For information about how the generated interop assemblies are used at runtime to bridge managed code to native IL2CPP, see [IL2CPP Runtime Integration](#4.2.2). For general IL2CPP support architecture, see [Unity IL2CPP](#4.2).

## Purpose

IL2CPP games compile C# code to native C++ during the Unity build process. This eliminates the managed IL code and type metadata that BepInEx normally relies on for plugin interaction. The interop generation pipeline solves this by:

1. **Analyzing the native binary** (`GameAssembly.dll`/`.so`) and metadata file (`global-metadata.dat`) to recover type information
2. **Generating dummy assemblies** that describe the game's types but contain no implementation
3. **Creating interop assemblies** that provide managed wrappers around native function calls via P/Invoke

This allows plugins to be written against familiar C# types while the interop runtime handles marshalling calls to/from native code.

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:1-113]()

## Generation Manager

The `Il2CppInteropManager` class orchestrates the entire generation process and is invoked during preloader initialization.

```mermaid
graph TB
    Preloader["Preloader.Run()"]
    Init["Il2CppInteropManager.Initialize()"]
    CheckGen["CheckIfGenerationRequired()"]
    Generate["GenerateInteropAssemblies()"]
    SetupRuntime["Il2CppInteropRuntime.Create()"]
    
    Preloader --> Init
    Init --> CheckGen
    CheckGen -->|"Hash mismatch or no cache"| Generate
    CheckGen -->|"Hash match"| SetupRuntime
    Generate --> SetupRuntime
```

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:39-143]()

## Configuration Options

The generation process is controlled by several configuration entries that affect behavior and output:

| Configuration Key | Default | Purpose |
|------------------|---------|---------|
| `UpdateInteropAssemblies` | `true` | Whether to automatically regenerate when outdated [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:48-55]() |
| `UnityBaseLibrariesSource` | `https://unity.bepinex.dev/libraries/{VERSION}.zip` | URL template for Unity base library downloads [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:57-65]() |
| `UnhollowerDeobfuscationRegex` | `""` | RegEx for renaming obfuscated type/member names [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:67-74]() |
| `ScanMethodRefs` | `Environment.Is64BitProcess` | Enable xref scanning for dead method detection [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:76-79]() |
| `DumpDummyAssemblies` | `false` | Save Cpp2IL dummy assemblies to disk [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:81-85]() |
| `IL2CPPInteropAssembliesPath` | `{BepInEx}` | Base path for interop assembly storage [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:86-94]() |
| `PreloadIL2CPPInteropAssemblies` | `true` | Automatically load interop assemblies before plugins [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:96-102]() |
| `GlobalMetadataPath` | `{GameDataPath}/il2cpp_data/Metadata/global-metadata.dat` | Path to IL2CPP metadata file [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:104-113]() |

**Path Placeholders**: The path configurations support `{BepInEx}`, `{ProcessName}`, and `{GameDataPath}` template substitution [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:86-113]().

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:48-113]()

## Generation Pipeline Architecture

The generation process follows a linear pipeline with distinct stages:

```mermaid
graph LR
    subgraph Inputs["Input Files"]
        GameAsm["GameAssembly.dll/so"]
        Metadata["global-metadata.dat"]
        UnityLibs["Unity Base Libraries"]
    end
    
    subgraph Stage1["Stage 1: Cpp2IL"]
        Cpp2IL["LibCpp2IlBinaryRegistry & Cpp2IL"]
        DummyAsm["AsmResolver AssemblyDefinitions"]
    end
    
    subgraph Stage2["Stage 2: Il2CppInterop.Generator"]
        InteropGen["Il2CppInteropGenerator"]
        InteropAsm["Interop Assemblies"]
    end
    
    subgraph Output["Output & Caching"]
        HashFile["assembly-hash.txt"]
    end
    
    GameAsm --> Cpp2IL
    Metadata --> Cpp2IL
    Cpp2IL --> DummyAsm
    
    DummyAsm --> InteropGen
    UnityLibs --> InteropGen
    InteropGen --> InteropAsm
    InteropAsm --> HashFile
```

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:39-46]()

## Hash-Based Regeneration Detection

To avoid unnecessary regeneration on every game launch, the manager computes hashes of all input files and dependencies to validate cache integrity.

```mermaid
flowchart TD
    Start["CheckIfGenerationRequired"]
    DirExists{"interop/ directory exists?"}
    HashExists{"assembly-hash.txt exists?"}
    Compute["ComputeHash"]
    Compare{"Hash matches stored hash?"}
    UpdateCfg{"UpdateInteropAssemblies config = true?"}
    
    Start --> DirExists
    DirExists -->|No| GenRequired["Return true"]
    DirExists -->|Yes| HashExists
    HashExists -->|No| UpdateCfg
    HashExists -->|Yes| Compute
    Compute --> Compare
    Compare -->|Match| NoGen["Return false"]
    Compare -->|Mismatch| UpdateCfg
    UpdateCfg -->|No| LogWarn["Log warning"]
    UpdateCfg -->|Yes| GenRequired
    LogWarn --> NoGen
```

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:125-143]()

## Unity Base Libraries Download

Before generation can begin, Unity's base libraries (`mscorlib.dll`, `UnityEngine.dll`, etc.) must be available for the interop generator to reference.

```mermaid
sequenceDiagram
    participant Manager as Il2CppInteropManager
    participant Config as UnityBaseLibrariesSource
    participant FS as File System
    participant HTTP as HTTP Client
    
    Manager->>Config: Resolve URL template with version
    Manager->>FS: Check unity-libs/ directory
    
    alt File exists locally
        FS-->>Manager: Use existing file
    else File missing
        Manager->>HTTP: Download ZIP
        HTTP-->>Manager: ZIP stream
        Manager->>FS: Save to unity-libs/
    end
    
    Manager->>FS: Extract ZIP to unity-libs/
```

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:57-65]()

## Stage 1: Cpp2IL Execution and Assembly Conversion

Cpp2IL analyzes the native IL2CPP binary and metadata to reconstruct type definitions as managed assemblies (`AsmResolver.DotNet.AssemblyDefinition`). 

BepInEx includes an internal converter class (`AsmToCecilConverter`) that bridges `AsmResolver` assemblies to Mono.Cecil `AssemblyDefinition` formats when needed by downstream patching or compilation steps.

```mermaid
graph TB
    subgraph Cpp2ILInputs["Inputs"]
        GameAsm["GameAssembly Path"]
        MetaPath["global-metadata.dat Path"]
    end
    
    subgraph Cpp2ILProcessing["Processing"]
        Init["LibCpp2IlBinaryRegistry & InstructionSetRegistry"]
        Build["Build Dummy Assemblies"]
    end
    
    subgraph Conversion["AsmToCecilConverter"]
        AsmRes["AsmResolver AssemblyDefinition"]
        Cecil["Mono.Cecil AssemblyDefinition"]
    end
    
    GameAsm --> Init
    MetaPath --> Init
    Init --> Build
    Build --> AsmRes
    AsmRes --> Cecil
```

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:39-46](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.AsmToCecilConverter.cs:10-62]()

## Stage 2: Il2CppInterop.Generator Execution

Il2CppInterop.Generator transforms the dummy assemblies into full interop assemblies with P/Invoke wrappers and marshalling code.

```mermaid
graph TB
    subgraph GeneratorInputs["Inputs"]
        DummyAsm["Cpp2IL Dummy Assemblies"]
        UnityLibs["Unity Base Libraries"]
    end
    
    subgraph GenerationProcess["Pipeline"]
        Create["Il2CppInteropGenerator.Create"]
        Run["Run Generation"]
    end
    
    subgraph GeneratedOutput["Output"]
        Interop["Interop Assemblies (.dll)"]
    end
    
    DummyAsm --> Create
    UnityLibs --> Create
    Create --> Run
    Run --> Interop
```

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:25-30]()

## Assembly Resolution and Preloading

Generated interop assemblies must be resolvable by the CLR when plugins reference types from them. The manager sets up custom assembly resolution and supports preloading assemblies in parallel prior to plugin loading.

```mermaid
graph LR
    PluginLoad["Plugin loads reference"]
    CLR["CLR AssemblyResolve event"]
    Handler["ResolveInteropAssemblies"]
    TryResolve["TryResolveDllAssembly"]
    
    PluginLoad --> CLR
    CLR --> Handler
    Handler --> TryResolve
```

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:96-102]()

## Key Classes and Files

| Class / File | Role |
|------------|------|
| `Il2CppInteropManager` | Main orchestrator for generation pipeline [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:39-40]() |
| `AsmToCecilConverter` | Internal converter between `AsmResolver` and Mono.Cecil [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.AsmToCecilConverter.cs:10-62]() |

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:39-143](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.AsmToCecilConverter.cs:10-62]()

---

