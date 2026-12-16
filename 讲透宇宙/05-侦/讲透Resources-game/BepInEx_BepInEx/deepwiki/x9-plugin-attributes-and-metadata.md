<!-- source: DeepWiki mcp.deepwiki.com · repo BepInEx/BepInEx · extra page Plugin Attributes and Metadata · fetched 2026-11-16 -->

# Plugin Attributes and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.Core/Bootstrap/BaseChainloader.cs](BepInEx.Core/Bootstrap/BaseChainloader.cs)
- [BepInEx.Core/Contract/Attributes.cs](BepInEx.Core/Contract/Attributes.cs)
- [BepInEx.Core/Contract/PluginInfo.cs](BepInEx.Core/Contract/PluginInfo.cs)
- [BepInEx.Preloader.Core/Patching/Attributes.cs](BepInEx.Preloader.Core/Patching/Attributes.cs)
- [BepInEx.Preloader.Core/Patching/PatcherPluginMetadata.cs](BepInEx.Preloader.Core/Patching/PatcherPluginMetadata.cs)

</details>



This page documents the attribute system used to define plugins in BepInEx and the metadata they provide. These attributes are essential for proper plugin identification, dependency management, and loading. For information about how plugins are loaded, see [Chainloader and Bootstrap](#3.2), and for information about plugin dependencies, see [Dependencies and Incompatibilities](#3.1.2).

## Overview

BepInEx uses C# attributes to mark classes as plugins and to define important metadata about them. These attributes are analyzed during plugin discovery and used to create a structured loading order, enforce dependencies, and verify compatibility.

```mermaid
classDiagram
    class BepInPlugin {
        +string GUID
        +string Name
        +Version Version
        +BepInPlugin(string GUID, string Name, string Version)
    }
    
    class BepInDependency {
        +string DependencyGUID
        +DependencyFlags Flags
        +Range VersionRange
        +BepInDependency(string DependencyGUID, DependencyFlags Flags)
        +BepInDependency(string guid, string version)
        +enum DependencyFlags
    }
    
    class BepInIncompatibility {
        +string IncompatibilityGUID
        +BepInIncompatibility(string IncompatibilityGUID)
    }
    
    class BepInProcess {
        +string ProcessName
        +BepInProcess(string ProcessName)
    }
    
    class PluginInfo {
        +BepInPlugin Metadata
        +IEnumerable~BepInProcess~ Processes
        +IEnumerable~BepInDependency~ Dependencies
        +IEnumerable~BepInIncompatibility~ Incompatibilities
        +string Location
        +object Instance
        +string TypeName
    }
    
    PluginInfo --> "1" BepInPlugin : contains
    PluginInfo --> "*" BepInProcess : contains
    PluginInfo --> "*" BepInDependency : contains
    PluginInfo --> "*" BepInIncompatibility : contains
```

Sources: [BepInEx.Core/Contract/Attributes.cs:12-234](), [BepInEx.Core/Contract/PluginInfo.cs:8-117]()

## Core Plugin Attributes

### BepInPlugin (Required)

The `BepInPlugin` attribute is **mandatory** for all plugins and provides the core identity information. It must be applied to the main plugin class.

```csharp
[BepInPlugin("com.example.plugin", "Example Plugin", "1.0.0")]
public class ExamplePlugin : BaseUnityPlugin
{
    // Plugin code
}
```

The attribute has three required parameters:

| Parameter | Description | Rules |
|-----------|-------------|-------|
| GUID | Unique identifier | Must only contain alphanumeric characters, dots, underscores, and hyphens |
| Name | Human-readable name | Should be descriptive and user-friendly |
| Version | Plugin version | Uses semantic versioning (SemVer) |

If any of these parameters are invalid (e.g., empty GUID, null name, invalid version format), the plugin will be skipped during loading. The `TryParseLongVersion` method [BepInEx.Core/Contract/Attributes.cs:48-64]() handles parsing the version string, falling back to a `System.Version` parse if `SemanticVersioning.Version.TryParse` fails.

Sources: [BepInEx.Core/Contract/Attributes.cs:19-76](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:53-70]()

### BepInProcess (Optional)

The `BepInProcess` attribute specifies which game processes the plugin should run on. If not specified, the plugin will run on all processes.

```csharp
[BepInPlugin("com.example.plugin", "Example Plugin", "1.0.0")]
[BepInProcess("GameExecutable.exe")]
[BepInProcess("AlternateExecutable.exe")]
public class ExamplePlugin : BaseUnityPlugin
{
    // Plugin code
}
```

You can apply multiple `BepInProcess` attributes to target multiple executables. If at least one of them matches the current process name, the plugin will be loaded.

Sources: [BepInEx.Core/Contract/Attributes.cs:214-234](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:245-258]()

### BepInDependency (Optional)

The `BepInDependency` attribute defines dependencies on other plugins. This ensures that dependent plugins are loaded in the correct order.

```csharp
[BepInPlugin("com.example.plugin", "Example Plugin", "1.0.0")]
[BepInDependency("com.example.dependency", BepInDependency.DependencyFlags.HardDependency)]
[BepInDependency("com.example.optional", BepInDependency.DependencyFlags.SoftDependency)]
[BepInDependency("com.example.versioned", ">=2.0.0")]
public class ExamplePlugin : BaseUnityPlugin
{
    // Plugin code
}
```

Dependencies can be defined as either:
- **Hard dependencies** (default): The plugin will not load if the dependency is missing. This is represented by `DependencyFlags.HardDependency` [BepInEx.Core/Contract/Attributes.cs:94]().
- **Soft dependencies**: The plugin will still load even if the dependency is missing. This is represented by `DependencyFlags.SoftDependency` [BepInEx.Core/Contract/Attributes.cs:99]().
- **Version-specific dependencies**: The plugin requires a specific version range of the dependency. This uses `SemanticVersioning.Range` [BepInEx.Core/Contract/Attributes.cs:151]() for parsing.

For version-specific dependencies, BepInEx uses the semantic versioning range format (e.g., `>=1.0.0`, `^2.0.0`, `~1.2.0`). The constructor `BepInDependency(string guid, string version)` [BepInEx.Core/Contract/Attributes.cs:135]() is used for versioned dependencies, which internally calls `Range.Parse(version)` [BepInEx.Core/Contract/Attributes.cs:138]().

Sources: [BepInEx.Core/Contract/Attributes.cs:82-172](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:346-400]()

### BepInIncompatibility (Optional)

The `BepInIncompatibility` attribute specifies plugins that are incompatible with the current plugin. If any incompatible plugins are loaded, the current plugin will not load.

```csharp
[BepInPlugin("com.example.plugin", "Example Plugin", "1.0.0")]
[BepInIncompatibility("com.example.incompatible")]
public class ExamplePlugin : BaseUnityPlugin
{
    // Plugin code
}
```

Sources: [BepInEx.Core/Contract/Attributes.cs:177-208](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:266-291]()

## Patcher Plugin Attributes

Patcher plugins, which operate during the preloader phase, use a separate set of attributes to define their metadata and targeting information.

### PatcherPluginInfoAttribute (Required for Patcher Plugins)

The `PatcherPluginInfoAttribute` is analogous to `BepInPlugin` but is used specifically for patcher plugins. It provides the unique identifier, name, and version for a patcher plugin.

```csharp
[PatcherPluginInfo("com.example.patcher", "Example Patcher", "1.0.0")]
public class ExamplePatcher
{
    // Patcher code
}
```

Like `BepInPlugin`, it requires a GUID, Name, and Version. The `TryParseLongVersion` method [BepInEx.Preloader.Core/Patching/Attributes.cs:41-57]() handles version parsing.

Sources: [BepInEx.Preloader.Core/Patching/Attributes.cs:9-79]()

### TargetAssemblyAttribute (Optional for Patcher Methods)

The `TargetAssemblyAttribute` specifies which assembly a patcher method intends to modify.

```csharp
[TargetAssembly("Assembly-CSharp.dll")]
public static void PatchMethod(AssemblyDefinition assembly)
{
    // Patch logic
}
```

The `TargetAssembly` property [BepInEx.Preloader.Core/Patching/Attributes.cs:105]() holds the short filename of the assembly. A special constant `TargetAssemblyAttribute.AllAssemblies` [BepInEx.Preloader.Core/Patching/Attributes.cs:91]() can be used to target all possible assemblies.

Sources: [BepInEx.Preloader.Core/Patching/Attributes.cs:85-106]()

### TargetTypeAttribute (Optional for Patcher Methods)

The `TargetTypeAttribute` allows a patcher method to target a specific type within an assembly.

```csharp
[TargetType("Assembly-CSharp.dll", "Namespace.ClassName")]
public static void PatchSpecificType(AssemblyDefinition assembly)
{
    // Patch logic for a specific type
}
```

This attribute takes both the `TargetAssembly` [BepInEx.Preloader.Core/Patching/Attributes.cs:125]() and the full `TargetType` name [BepInEx.Preloader.Core/Patching/Attributes.cs:130]() as parameters.

Sources: [BepInEx.Preloader.Core/Patching/Attributes.cs:111-131]()

## Plugin Metadata Processing

The diagram below illustrates how BepInEx processes plugin attributes and builds the plugin metadata structure:

```mermaid
flowchart TD
    A["AssemblyDiscovery"] --> B["TypeAnalysis"]
    B --> C{"HasBepInPlugin"}
    C -->|"Yes"| D["ExtractPluginMetadata"]
    C -->|"No"| E["SkipType"]
    
    D --> F["ValidateGUID"]
    F -->|"Valid"| G["ExtractProcessFilters"]
    F -->|"Invalid"| E
    
    G --> H["ExtractDependencies"]
    H --> I["ExtractIncompatibilities"]
    
    I --> J["CreatePluginInfo"]
    J --> K["AddtoPluginList"]
    
    subgraph "ValidationSteps"
        F
        L["ValidateVersion"]
        M["ValidateName"]
    end
    
    F --> L
    L -->|"Valid"| M
    L -->|"Invalid"| E
    M -->|"Valid"| G
    M -->|"Invalid"| E
```

Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:28-90]()

## PluginInfo Class

The `PluginInfo` class serves as a container for all plugin metadata and is used throughout the plugin loading process. It encapsulates the following information:

| Property | Type | Description |
|----------|------|-------------|
| Metadata | BepInPlugin | Core plugin information (GUID, name, version) |
| Processes | IEnumerable\<BepInProcess\> | List of processes this plugin targets |
| Dependencies | IEnumerable\<BepInDependency\> | List of plugin dependencies |
| Incompatibilities | IEnumerable\<BepInIncompatibility\> | List of incompatible plugins |
| Location | string | File path to the plugin DLL |
| Instance | object | The instantiated plugin object (null until loaded) |
| TypeName | string | Full name of the plugin class |

The `PluginInfo` class also implements the `ICacheable` interface, allowing BepInEx to cache plugin metadata between game launches to improve loading speed.

Sources: [BepInEx.Core/Contract/PluginInfo.cs:13-117]()

## PatcherPluginMetadata Class

For patcher plugins, the `PatcherPluginMetadata` class [BepInEx.Preloader.Core/Patching/PatcherPluginMetadata.cs:9]() stores cached information about a patcher. It primarily holds the `TypeName` [BepInEx.Preloader.Core/Patching/PatcherPluginMetadata.cs:14]() of the patcher. This class also implements `ICacheable` [BepInEx.Preloader.Core/Patching/PatcherPluginMetadata.cs:9](), enabling efficient caching of patcher information.

Sources: [BepInEx.Preloader.Core/Patching/PatcherPluginMetadata.cs:9-20]()

## Plugin Discovery and Loading

The following diagram illustrates how plugins are discovered, analyzed, and loaded:

```mermaid
sequenceDiagram
    participant Chainloader as BaseChainloader
    participant TypeLoader as TypeLoader
    participant Cecil as MonoCecil
    participant PluginInstance as PluginInstance
    
    Chainloader->>TypeLoader: FindPluginTypes()
    TypeLoader->>Cecil: Read assemblies from plugins directory
    Cecil-->>TypeLoader: Return assembly definitions
    TypeLoader->>Cecil: Analyze types for BepInPlugin attribute
    Cecil-->>TypeLoader: Return matching types
    TypeLoader-->>Chainloader: Return plugin info list
    
    Chainloader->>Chainloader: ModifyLoadOrder()
    Note over Chainloader: Group plugins by GUID<br/>Skip duplicate GUIDs<br/>Filter by process name<br/>Check incompatibilities<br/>Sort by dependencies
    
    loop For each plugin
        Chainloader->>Chainloader: Check dependencies
        Chainloader->>PluginInstance: Load plugin
        PluginInstance-->>Chainloader: Return plugin instance
        Chainloader->>Chainloader: Store in Plugins dictionary
    end
```

Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:188-427]()

## Best Practices

### GUID Conventions

The plugin GUID should be globally unique and follow these conventions:
- Use reverse domain notation (e.g., `com.company.project.plugin`)
- Keep it consistent between versions
- Only use alphanumeric characters, dots, underscores, and hyphens

### Version Management

- Use semantic versioning (SemVer) for your plugin versions
- Increment the version number for each release
- Major version changes indicate breaking changes
- Minor version changes indicate new features
- Patch version changes indicate bug fixes

### Dependency Management

- Only declare hard dependencies when your plugin absolutely requires another plugin
- Use soft dependencies when your plugin can function without the dependency
- Be specific with version requirements when necessary
- Test your plugin both with and without its soft dependencies

### Process Targeting

- Only specify process names if your plugin is designed for specific executables
- For multi-executable games, consider which processes actually need your plugin
- Test your plugin on all targeted processes

## Technical Implementation

BepInEx uses Mono.Cecil to analyze assemblies and extract plugin metadata at runtime. The metadata is then used to create a dependency graph, which determines the order in which plugins are loaded.

The `BaseChainloader` class handles the overall plugin loading process and validation checks. The `MetadataHelper` class provides utilities for working with custom attributes.

Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:28-90](), [BepInEx.Core/Contract/Attributes.cs:12-234]()

## Common Issues and Troubleshooting

### Plugin Not Loading

If your plugin isn't loading, check the following:
- Ensure the `BepInPlugin` attribute is present and has valid parameters
- Check that the GUID doesn't contain invalid characters
- Verify that the version string is in a valid format
- If using `BepInProcess`, confirm that the process name is correct
- Check the BepInEx console or log for specific errors

### Dependency Issues

If your plugin has dependency issues:
- Ensure all hard dependencies are installed
- Check that version requirements for dependencies are met
- Verify that there are no circular dependencies
- Look for incompatibility conflicts

Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:346-400]()

---

