<!-- source: DeepWiki mcp.deepwiki.com · repo BepInEx/BepInEx · extra page Dependencies and Incompatibilities · fetched 2026-11-16 -->

# Dependencies and Incompatibilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.Core/Bootstrap/BaseChainloader.cs](BepInEx.Core/Bootstrap/BaseChainloader.cs)
- [BepInEx.Core/Contract/Attributes.cs](BepInEx.Core/Contract/Attributes.cs)
- [BepInEx.Core/Contract/PluginInfo.cs](BepInEx.Core/Contract/PluginInfo.cs)
- [BepInEx.Preloader.Core/Patching/Attributes.cs](BepInEx.Preloader.Core/Patching/Attributes.cs)
- [BepInEx.Preloader.Core/Patching/PatcherPluginMetadata.cs](BepInEx.Preloader.Core/Patching/PatcherPluginMetadata.cs)

</details>



This document explains how BepInEx handles plugin dependencies and incompatibilities at the framework level. It covers the attribute system for declaring dependencies between plugins (`BepInDependency`), incompatibility handling (`BepInIncompatibility`), semantic version range parsing, hard versus soft dependencies, and the resolution pipeline implemented within `BaseChainloader<TPlugin>` that ensures plugins load in correct topological order.

For information about the broader plugin loading pipeline, see [Chainloader and Bootstrap](#3.2). For details on plugin metadata attributes like `BepInPlugin`, see [Plugin Attributes and Metadata](#3.1.1).

---

## Overview

BepInEx provides a declarative attribute-based system for expressing dependencies and incompatibilities between plugins. Plugin authors annotate plugin classes with `BepInDependency` and `BepInIncompatibility`, and the chainloader parses these using Mono.Cecil during plugin discovery to execute validation, filtering, and topological sorting before instantiation.

```mermaid
graph TB
    PluginClass["Plugin Class with Attributes<br/>(BaseUnityPlugin)"]
    Discovery["BaseChainloader<TPlugin>.ToPluginInfo()"]
    PluginInfo["PluginInfo Object"]
    ModifyLoadOrder["BaseChainloader<TPlugin>.ModifyLoadOrder()"]
    TopologicalSort["Utility.TopologicalSort()"]
    LoadPlugins["BaseChainloader<TPlugin>.LoadPlugins()"]
    ValidationLoop["Runtime Dependency Validation Loop"]
    
    PluginClass -->|"Scanned by"| Discovery
    Discovery -->|"Returns"| PluginInfo
    PluginInfo -->|"Exposes Dependencies[]<br/>and Incompatibilities[]"| ModifyLoadOrder
    ModifyLoadOrder -->|"Filters conflicts"| TopologicalSort
    TopologicalSort -->|"Outputs sorted GUIDs"| LoadPlugins
    LoadPlugins -->|"Invokes"| ValidationLoop
    ValidationLoop -->|"Verifies hard dependencies<br/>and SemVer ranges"| ValidationLoop
```
Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:28-90](), [BepInEx.Core/Contract/Attributes.cs:82-208](), [BepInEx.Core/Contract/PluginInfo.cs:13-35]()

---

## BepInDependency Attribute

The `BepInDependency` attribute declares that a plugin depends on another plugin. Dependencies are loaded prior to the dependent plugin.

### Basic Usage

```csharp
[BepInPlugin("com.example.myplugin", "My Plugin", "1.0.0")]
[BepInDependency("com.example.library")]  // Hard dependency
public class MyPlugin : BaseUnityPlugin { }
```

### Hard vs Soft Dependencies

The `DependencyFlags` enum distinguishes between two types of dependencies:

| Flag | Behavior | Use Case |
|------|----------|----------|
| `HardDependency` | Plugin will not load if dependency is missing or version mismatch occurs | Required functionality, will crash or fail without it |
| `SoftDependency` | Plugin loads even if dependency is absent, but dependency loads first if present | Optional integrations, compatibility bridges |

```csharp
// Hard dependency (default)
[BepInDependency("com.example.required", BepInDependency.DependencyFlags.HardDependency)]

// Soft dependency
[BepInDependency("com.example.optional", BepInDependency.DependencyFlags.SoftDependency)]
```
Sources: [BepInEx.Core/Contract/Attributes.cs:82-114](), [BepInEx.Core/Contract/Attributes.cs:88-100]()

### Version Ranges

When specifying a version range, the dependency is automatically treated as a hard dependency. Version ranges use semantic versioning syntax via the `SemanticVersioning.Range` library.

```csharp
// Exact version
[BepInDependency("com.example.library", "1.2.3")]

// Minimum version
[BepInDependency("com.example.library", ">=1.0.0")]

// Range
[BepInDependency("com.example.library", ">=1.0.0 <2.0.0")]

// Compatible versions (^)
[BepInDependency("com.example.library", "^1.2.3")]  // >=1.2.3 <2.0.0
```

The `VersionRange` property stores the parsed range using the `SemanticVersioning.Range` type. The chainloader validates that the loaded plugin version satisfies this range.
Sources: [BepInEx.Core/Contract/Attributes.cs:116-143](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:362-364]()

### Metadata Extraction via Mono.Cecil

Dependencies are extracted from compiled plugin assemblies using Mono.Cecil during the discovery phase via `BepInDependency.FromCecilType`:

```mermaid
graph LR
    CecilType["TypeDefinition<br/>(Mono.Cecil)"]
    FromCecilType["BepInDependency.FromCecilType()"]
    CustomAttrs["CustomAttribute[]"]
    DependencyList["IEnumerable&lt;BepInDependency&gt;"]
    TargetPluginInfo["PluginInfo.Dependencies"]
    
    CecilType -->|"Reads attributes"| FromCecilType
    FromCecilType -->|"Parses arguments"| CustomAttrs
    CustomAttrs -->|"Constructs"| DependencyList
    DependencyList -->|"Assigned to"| TargetPluginInfo
```
Sources: [BepInEx.Core/Contract/Attributes.cs:171-179](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:73-74]()

---

## BepInIncompatibility Attribute

The `BepInIncompatibility` attribute declares that a plugin cannot coexist with another plugin identified by its GUID. If both plugins are present, the one processed later will be skipped.

### Usage

```csharp
[BepInPlugin("com.example.newimpl", "New Implementation", "2.0.0")]
[BepInIncompatibility("com.example.oldimpl")]  // Cannot load with old implementation
public class NewPlugin : BaseUnityPlugin { }
```

Multiple incompatibilities can be declared by stacking the attribute:

```csharp
[BepInIncompatibility("com.example.conflictA")]
[BepInIncompatibility("com.example.conflictB")]
public class MyPlugin : BaseUnityPlugin { }
```

### Incompatibility Resolution

During load order modification, the chainloader evaluates each plugin's incompatibilities against:
1. Plugins already loaded into the active session (`Plugins` dictionary).
2. Plugins currently being processed in the active discovery batch (`pluginsByGuid` dictionary).

If any incompatible plugin is detected, the current plugin is removed from the load queue, and an error entry is logged to `DependencyErrors`.
Sources: [BepInEx.Core/Contract/Attributes.cs:174-208](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:266-284]()

---

## Dependency Resolution Algorithm

The chainloader processes discovered plugins through several structured stages prior to instantiation.

### Stage 1: Version Selection

When multiple plugins with identical GUIDs are discovered across assemblies, only the highest version is selected for loading. Older or duplicate versions are skipped.
Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:226-264]()

### Stage 2: Process Filtering

Plugins marked with `BepInProcess` attributes are filtered against the active process name (`Paths.ProcessName`). If process filters are defined and none match the current executable, the plugin is skipped.
Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:246-258]()

### Stage 3: Incompatibility Filtering

The chainloader checks incompatibilities against already loaded plugins and active batch members, pruning conflicting entries.
Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:266-284]()

### Stage 4: BepInEx Version Check

The chainloader verifies that each plugin targets a compatible BepInEx version by reading `TargettedBepInExVersion` from the assembly's reference to `BepInEx.Core`.

Version compatibility rules:
- Major version must match exactly (`pluginTarget.Major != CurrentAssemblyVersion.Major`).
- Minor version must not exceed the current BepInEx minor version.
- Build number must not exceed the current BepInEx build if minor versions match.

```csharp
// From BaseChainloader.cs
if (pluginTarget.Major != CurrentAssemblyVersion.Major) return true;  // Incompatible
if (pluginTarget.Minor > CurrentAssemblyVersion.Minor) return true;   // Incompatible
if (pluginTarget.Minor < CurrentAssemblyVersion.Minor) return false;  // Compatible
return pluginTarget.Build > CurrentAssemblyVersion.Build;             // Check build
```

If a target version mismatch occurs, a warning is logged, though execution may proceed unless constrained by hard rules.
Sources: [BepInEx.Core/Contract/PluginInfo.cs:48](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:76-78](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:102-110](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:285-291]()

### Stage 5: Topological Sort

The surviving plugins are sorted using `Utility.TopologicalSort` to establish a dependency-safe load order. This ensures dependency `B` loads before dependent `A`.
Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:261-262](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:295-305]()

---

## Runtime Dependency Validation

Even after topological sorting, each plugin's dependencies are validated during the loading phase inside `LoadPlugins`.

### Validation Loop Flow

```mermaid
sequenceDiagram
    participant Chainloader as BaseChainloader<TPlugin>
    participant Validator as Runtime Validation Loop
    participant Store as Plugins / processedPlugins
    
    Chainloader->>Validator: Iterate sorted PluginInfo list
    loop For each plugin and dependency
        Validator->>Store: Query dependency GUID existence
        alt Dependency exists
            Validator->>Validator: Validate VersionRange satisfaction
        else Dependency missing
            Validator->>Validator: Check if HardDependency
        end
        alt Check fails & HardDependency
            Validator->>Chainloader: Mark plugin invalid / add to missingDependencies
        else Check passes
            Validator->>Chainloader: Proceed to instantiation
        end
    end
```
Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:343-424]()

### Dependency Existence Check

```csharp
// Check if dependency was processed in this batch
var dependencyExists = processedPlugins.TryGetValue(dependency.DependencyGUID, out var pluginVersion);

// Or if it was loaded in a previous batch
if (!dependencyExists)
{
    dependencyExists = Plugins.TryGetValue(dependency.DependencyGUID, out var pluginInfo);
    pluginVersion = pluginInfo?.Metadata.Version;
}
```
Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:121](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:353-360]()

### Version Range Validation

If a dependency specifies a `VersionRange`, the resolved version must satisfy it:

```csharp
if (!dependencyExists || 
    dependency.VersionRange != null && !dependency.VersionRange.IsSatisfied(pluginVersion))
{
    if (IsHardDependency(dependency))
        missingDependencies.Add(dependency);
}
```
Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:362-368]()

### Invalid Dependency Chain Detection

If a plugin depends on another plugin that failed its initialization checks, the dependent plugin is skipped to prevent cascading faults:

```csharp
if (invalidPlugins.Contains(dependency.DependencyGUID) && IsHardDependency(dependency))
{
    dependsOnInvalidPlugin = true;
    break;
}
```
Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:372-376](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:381-388]()

---

## Error Messages and Diagnostics

The chainloader accumulates dependency errors in the `DependencyErrors` collection, surfacing detailed error descriptions.

| Error Type | Message Format | Cause |
|------------|----------------|-------|
| Incompatibility | `Could not load [Plugin] because it is incompatible with: [list]` | Plugin conflicts with an active plugin |
| Version Mismatch | `Plugin [Plugin] targets a wrong version of BepInEx (...)` | Incompatible BepInEx core dependency |
| Missing Dependency | `Could not load [Plugin] because it has missing dependencies: [list]` | Hard dependency not found or version unsatisfied |
| Invalid Chain | `Skipping [Plugin] because it has a dependency that was not loaded.` | Cascading failure from a broken dependency link |

Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:127](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:280-283](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:287-290](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:390-399]()

---

## Caching of Dependency Metadata

Dependency and incompatibility attributes implement the `ICacheable` interface, enabling caching by `TypeLoader` to optimize startup performance.

### Serialization Format

```csharp
// BepInDependency serialization implementation
void Save(BinaryWriter bw)
{
    bw.Write(DependencyGUID);
    bw.Write((int)Flags);
    bw.Write(VersionRange?.ToString() ?? string.Empty);
}

// BepInIncompatibility serialization implementation
void Save(BinaryWriter bw) => bw.Write(IncompatibilityGUID);
```

Cached metadata is stored in disk cache files such as `BepInEx/cache/chainloader_typeloader.dat`.
Sources: [BepInEx.Core/Contract/Attributes.cs:155-159](), [BepInEx.Core/Contract/Attributes.cs:195-197](), [BepInEx.Core/Contract/PluginInfo.cs:64-72]()

---

## Best Practices

1. **Use Semantic Versioning** - Ensure plugin version strings conform to SemVer to allow robust range matching.
2. **Declare Hard Dependencies Explicitly** - Prevent silent failures by enforcing required libraries via `BepInDependency`.
3. **Utilize Soft Dependencies for Optional Features** - Keep core logic functional when optional enhancement mods are missing.
4. **Monitor `DependencyErrors`** - Inspect chainloader diagnostics when troubleshooting missing plugin loads.

Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:127]()

---

