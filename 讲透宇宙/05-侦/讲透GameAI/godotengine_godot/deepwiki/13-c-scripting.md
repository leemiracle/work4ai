<!-- source: DeepWiki mcp.deepwiki.com · repo godotengine/godot · page 13 C# Scripting · fetched 2026-11-12 -->

# C# Scripting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- modules/mono/SCsub
- modules/mono/build_scripts/mono_configure.py
- modules/mono/config.py
- modules/mono/editor/Godot.NET.Sdk/Godot.NET.Sdk/Sdk/Sdk.props
- modules/mono/editor/Godot.NET.Sdk/Godot.NET.Sdk/Sdk/Sdk.targets
- modules/mono/editor/Godot.NET.Sdk/Godot.SourceGenerators.Sample/Godot.SourceGenerators.Sample.csproj
- modules/mono/editor/GodotTools/GodotTools.Core/FileUtils.cs
- modules/mono/editor/GodotTools/GodotTools.Core/GodotTools.Core.csproj
- modules/mono/editor/GodotTools/GodotTools.ProjectEditor/DotNetSolution.cs
- modules/mono/editor/GodotTools/GodotTools.ProjectEditor/GodotTools.ProjectEditor.csproj
- modules/mono/editor/GodotTools/GodotTools.ProjectEditor/ProjectGenerator.cs
- modules/mono/editor/GodotTools/GodotTools.ProjectEditor/ProjectUtils.cs
- modules/mono/editor/GodotTools/GodotTools.Shared/GenerateGodotNupkgsVersions.targets
- modules/mono/editor/GodotTools/GodotTools.Shared/GodotTools.Shared.csproj
- modules/mono/editor/GodotTools/GodotTools/Build/BuildInfo.cs
- modules/mono/editor/GodotTools/GodotTools/Build/BuildManager.cs
- modules/mono/editor/GodotTools/GodotTools/Build/BuildOutputView.cs
- modules/mono/editor/GodotTools/GodotTools/Build/BuildSystem.cs
- modules/mono/editor/GodotTools/GodotTools/Build/MSBuildPanel.cs
- modules/mono/editor/GodotTools/GodotTools/CsProjOperations.cs
- modules/mono/editor/GodotTools/GodotTools/Export/ExportPlugin.cs
- modules/mono/editor/GodotTools/GodotTools/ExternalEditorId.cs
- modules/mono/editor/GodotTools/GodotTools/GodotSharpEditor.cs
- modules/mono/editor/GodotTools/GodotTools/GodotTools.csproj
- modules/mono/editor/GodotTools/GodotTools/HotReloadAssemblyWatcher.cs
- modules/mono/editor/GodotTools/GodotTools/Ides/GodotIdeManager.cs
- modules/mono/editor/GodotTools/GodotTools/Ides/MonoDevelop/Instance.cs
- modules/mono/editor/GodotTools/GodotTools/Ides/Rider/RiderLocatorEnvironment.cs
- modules/mono/editor/GodotTools/GodotTools/Ides/Rider/RiderPathManager.cs
- modules/mono/editor/GodotTools/GodotTools/Internals/Globals.cs
- modules/mono/editor/GodotTools/GodotTools/Internals/GodotSharpDirs.cs
- modules/mono/editor/GodotTools/GodotTools/Internals/Internal.cs
- modules/mono/editor/GodotTools/GodotTools/Utils/OS.cs
- modules/mono/editor/editor_internal_calls.cpp
- modules/mono/glue/GodotSharp/GodotPlugins/GodotPlugins.csproj
- modules/mono/glue/GodotSharp/GodotSharp.sln
- modules/mono/godotsharp_dirs.cpp
- modules/mono/godotsharp_dirs.h

</details>



This page describes the overall architecture of the C# scripting integration in Godot, implemented in the `modules/mono` directory. It covers how the module fits into the engine, the major components involved, and how they relate to each other at a high level.

For detailed coverage of specific subsystems, see:
- Runtime initialization and lifecycle: [CSharpLanguage & GDMono Runtime](#13.1)
- API wrapper generation: [C# Bindings Generation](#13.2)
- The C++/C# call bridge: [C++/C# Interop Bridge](#13.3)
- Editor and Build integration: [GodotTools & MSBuild Integration](#13.4)

---

## Purpose and Scope

The `mono` module adds C# as a first-class scripting language in Godot via the .NET runtime. It allows `.cs` files to be attached to Godot nodes and resources as scripts, provides all Godot engine API types as generated C# classes, and manages the lifetime of the .NET runtime alongside the engine. The module configuration and build rules are established via `modules/mono/config.py` [modules/mono/config.py:1-30]() and `modules/mono/SCsub` [modules/mono/SCsub:1-24](), while platform and editor integrations are handled through MSBuild and MSBuild integration tools like `GodotTools` [modules/mono/editor/GodotTools/GodotTools/GodotTools.csproj:1-64]().

Sources: [modules/mono/config.py:1-30](), [modules/mono/SCsub:1-24](), [modules/mono/editor/GodotTools/GodotTools/GodotTools.csproj:1-64]()

---

## Module Layout

The module lives entirely under `modules/mono/`. Key subdirectories:

| Directory | Purpose |
|---|---|
| `mono_gd/` | .NET runtime initialization (`GDMono`) and managed callback cache [modules/mono/mono_gd/gd_mono.h:61-61]() |
| `editor/` | `BindingsGenerator`, editor internal calls (`editor_internal_calls.cpp`), and hot-reload support [modules/mono/editor/bindings_generator.h:43-43](), [modules/mono/editor/editor_internal_calls.cpp:31-62]() |
| `glue/` | C++ interop stubs and the C# `GodotSharp` library source |
| `editor/GodotTools/` | The `GodotTools` editor plugin managing solution generation, MSBuild integration, and UI docks [modules/mono/editor/GodotTools/GodotTools/GodotSharpEditor.cs:24-37]() |
| `editor/Godot.NET.Sdk/` | The `Godot.NET.Sdk` MSBuild SDK package handling project compilation and target configurations [modules/mono/editor/Godot.NET.Sdk/Godot.NET.Sdk/Sdk/Sdk.props:1-31]() |
| `utils/` | Name conversion, path utilities (`GodotSharpDirs`), and string helpers [modules/mono/godotsharp_dirs.cpp:54-101]() |

The C# scripting module implements the `ScriptLanguage` abstraction [core/object/script_language.h:113-113](), allowing it to integrate with the engine's core object and resource systems.

Sources: [modules/mono/csharp_script.h:47-47](), [modules/mono/mono_gd/gd_mono.h:61-61](), [modules/mono/editor/bindings_generator.h:43-43](), [modules/mono/editor/editor_internal_calls.cpp:31-62](), [modules/mono/editor/GodotTools/GodotTools/GodotSharpEditor.cs:24-37](), [modules/mono/editor/Godot.NET.Sdk/Godot.NET.Sdk/Sdk/Sdk.props:1-31](), [modules/mono/godotsharp_dirs.cpp:54-101]()

---

## Major Components

**Major class overview — bridging natural language names to code entities:**

```mermaid
graph TD
    subgraph "C++ Side (modules/mono/)"
        CSharpLanguage["CSharpLanguage\n(csharp_script.h)"]
        CSharpScript["CSharpScript\n(csharp_script.h)"]
        CSharpInstance["CSharpInstance\n(csharp_script.h)"]
        GDMono["GDMono\n(mono_gd/gd_mono.h)"]
        ManagedCallbacksCache["GDMonoCache::ManagedCallbacks\n(mono_gd/gd_mono_cache.h)"]
        BindingsGenerator["BindingsGenerator\n(editor/bindings_generator.h)"]
    end

    subgraph "C# Side (modules/mono/glue/GodotSharp/)"
        ScriptManagerBridge["ScriptManagerBridge\n(ScriptManagerBridge.cs)"]
        ManagedCallbacksCS["ManagedCallbacks struct\n(ManagedCallbacks.cs)"]
        GodotObject["GodotObject\n(GodotObject.cs)"]
    end

    CSharpLanguage -->|"owns"| GDMono
    CSharpLanguage -->|"tracks"| CSharpScript
    CSharpScript -->|"creates"| CSharpInstance
    CSharpInstance -->|"gchandle to"| GodotObject
    GDMono -->|"populates"| ManagedCallbacksCache
    ManagedCallbacksCache -->|"calls into"| ScriptManagerBridge
    ScriptManagerBridge -->|"fills"| ManagedCallbacksCS
```

Sources: [modules/mono/csharp_script.h:47-386](), [modules/mono/mono_gd/gd_mono.h:61-153](), [modules/mono/mono_gd/gd_mono_cache.h:70-148](), [modules/mono/glue/GodotSharp/GodotSharp/Core/Bridge/ScriptManagerBridge.cs:20-110]()

---

### CSharpLanguage

`CSharpLanguage` is the singleton implementing the `ScriptLanguage` interface. It is registered with the engine's `ScriptServer` and acts as the entry point for C# script operations. For details on its runtime integration and lifecycle management, see [CSharpLanguage & GDMono Runtime](#13.1).

Sources: [modules/mono/csharp_script.h:47-47](), [modules/mono/csharp_script.cpp:82-99]()

### CSharpScript & CSharpInstance

`CSharpScript` represents the script resource for `.cs` files, containing class metadata and type information (`TypeInfo`). `CSharpInstance` serves as the `ScriptInstance` attached to runtime instances of Godot objects. For details, see [CSharpLanguage & GDMono Runtime](#13.1).

Sources: [modules/mono/csharp_script.h:46-124]()

### GDMono & ManagedCallbacks

`GDMono` manages the .NET runtime lifetime, including initialization via `hostfxr` and project assembly loading. `GDMonoCache::ManagedCallbacks` provides function pointers bridging C++ calls into managed counterparts. For details, see [CSharpLanguage & GDMono Runtime](#13.1) and [C++/C# Interop Bridge](#13.3).

Sources: [modules/mono/mono_gd/gd_mono.h:61-153](), [modules/mono/mono_gd/gd_mono_cache.h:70-148]()

### BindingsGenerator

`BindingsGenerator` inspects Godot's `ClassDB` and API documentation to produce C# proxy classes for the engine API. For details, see [C# Bindings Generation](#13.2).

Sources: [modules/mono/editor/bindings_generator.h:43-43]()

### GodotTools & MSBuild Integration

The `GodotTools` editor plugin and `Godot.NET.Sdk` provide IDE solution generation, MSBuild project building, and NuGet package configurations. For details, see [GodotTools & MSBuild Integration](#13.4).

Sources: [modules/mono/editor/GodotTools/GodotTools/GodotSharpEditor.cs:62-117](), [modules/mono/editor/Godot.NET.Sdk/Godot.NET.Sdk/Sdk/Sdk.props:1-31]()

---

## Initialization Sequence

**From engine startup to a running C# script:**

```mermaid
sequenceDiagram
    participant Main as "Main (engine)"
    participant CSLang as "CSharpLanguage::init()"
    participant GDMono as "GDMono::initialize()"
    participant hostfxr as "hostfxr / CoreCLR"
    participant SMBridge as "ScriptManagerBridge (C#)"
    participant Cache as "GDMonoCache"

    Main->>CSLang: "ScriptServer registers CSharpLanguage"
    CSLang->>GDMono: "memnew(GDMono); initialize()"
    GDMono->>hostfxr: "find_hostfxr(); load_hostfxr()"
    hostfxr-->>GDMono: "hostfxr_get_runtime_delegate"
    GDMono->>SMBridge: "Load project assemblies"
    SMBridge-->>GDMono: "Provide ManagedCallbacks"
    GDMono->>Cache: "Populate managed_callbacks struct"
```

Sources: [modules/mono/csharp_script.cpp:102-134](), [modules/mono/mono_gd/gd_mono.cpp:166-180](), [modules/mono/mono_gd/gd_mono.cpp:70-70](), [modules/mono/mono_gd/gd_mono.h:129-134](), [modules/mono/mono_gd/gd_mono_cache.h:70-148]()

---

## Hot Reload

Hot reload is supported via assembly reloading in the .NET runtime, managed in the editor by components such as `HotReloadAssemblyWatcher` and `MSBuildPanel` [modules/mono/editor/GodotTools/GodotTools/Build/MSBuildPanel.cs:75-94](), and integrated with `ExportPlugin` for export workflows [modules/mono/editor/GodotTools/GodotTools/Export/ExportPlugin.cs:19-36](). State backup is preserved across reloads to restore C# object states.

Sources: [modules/mono/editor/GodotTools/GodotTools/Build/MSBuildPanel.cs:75-94](), [modules/mono/editor/GodotTools/GodotTools/Export/ExportPlugin.cs:19-36]()

---

