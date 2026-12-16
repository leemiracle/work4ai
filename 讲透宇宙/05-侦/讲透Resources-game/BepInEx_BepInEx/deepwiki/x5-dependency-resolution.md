<!-- source: DeepWiki mcp.deepwiki.com · repo BepInEx/BepInEx · extra page Dependency Resolution · fetched 2026-11-16 -->

# Dependency Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.Core/Bootstrap/BaseChainloader.cs](BepInEx.Core/Bootstrap/BaseChainloader.cs)
- [BepInEx.Core/Bootstrap/TypeLoader.cs](BepInEx.Core/Bootstrap/TypeLoader.cs)
- [BepInEx.Core/Contract/PluginInfo.cs](BepInEx.Core/Contract/PluginInfo.cs)
- [BepInEx.Core/Utility.cs](BepInEx.Core/Utility.cs)
- [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs](BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs)

</details>



## Purpose and Scope

This document details the dependency resolution system in BepInEx, which determines the correct load order for plugins and validates their dependencies before loading. The system ensures that plugins load in an order that satisfies their dependency requirements, detects circular dependencies, and handles version conflicts, incompatibilities, and missing dependencies.

For information about how plugins are discovered and their metadata is cached, see [Plugin Discovery and Caching](). For details on plugin attributes and metadata, see [Plugin Attributes and Metadata]().

Sources: `[BepInEx.Core/Bootstrap/BaseChainloader.cs:15-111]()`

## Overview

Dependency resolution in BepInEx operates as a two-phase system:

1. **Planning Phase** (`ModifyLoadOrder`): Filters plugins, selects versions, checks incompatibilities, and performs topological sorting to determine load order.
2. **Execution Phase** (`LoadPlugins`): Validates dependencies during actual loading and handles load-time failures.

This separation allows the system to detect issues early and provide comprehensive error messages before any plugin code executes.

```mermaid
graph TB
    DiscoverPlugins["DiscoverPlugins()"]
    ModifyLoadOrder["ModifyLoadOrder()"]
    LoadPlugins["LoadPlugins()"]
    
    DiscoverPlugins --> ModifyLoadOrder
    ModifyLoadOrder --> LoadPlugins
    
    subgraph "Planning Phase"
        GroupByGUID["Group by GUID"]
        SelectVersion["Select Highest Version"]
        CheckProcess["Check Process Filters"]
        CheckIncompat["Check Incompatibilities"]
        CheckBepInEx["Check BepInEx Version"]
        TopoSort["Topological Sort"]
        
        ModifyLoadOrder --> GroupByGUID
        GroupByGUID --> SelectVersion
        SelectVersion --> CheckProcess
        CheckProcess --> CheckIncompat
        CheckIncompat --> CheckBepInEx
        CheckBepInEx --> TopoSort
    end
    
    subgraph "Execution Phase"
        ValidateDeps["Validate Dependencies"]
        LoadAssembly["Load Assembly"]
        InstantiatePlugin["Instantiate Plugin"]
        
        LoadPlugins --> ValidateDeps
        ValidateDeps --> LoadAssembly
        LoadAssembly --> InstantiatePlugin
    end
```
Sources: `[BepInEx.Core/Bootstrap/BaseChainloader.cs:15-128]()`

## Plugin Selection and Filtering

### GUID-Based Grouping and Version Selection

The first step in dependency resolution groups all discovered plugins by their GUID. When multiple plugins share the same GUID, only the highest version is selected for loading. This prevents duplicate plugin loading and ensures consistent behavior.

```mermaid
graph LR
    Plugins["Discovered Plugins"]
    Group["Group by GUID"]
    Select["Select Highest Version"]
    Filtered["Filtered Plugin List"]
    
    Plugins --> Group
    Group --> Select
    Select --> Filtered
    
    subgraph "Example"
        P1["MyPlugin v1.0.0"]
        P2["MyPlugin v1.5.0"]
        P3["MyPlugin v1.2.0"]
        Selected["MyPlugin v1.5.0<br/>(selected)"]
        
        P1 -.->|same GUID| Selected
        P2 -.->|highest version| Selected
        P3 -.->|same GUID| Selected
    end
```
Sources: `[BepInEx.Core/Bootstrap/BaseChainloader.cs:28-90]`, `[BepInEx.Core/Contract/PluginInfo.cs:13-48]()`

The implementation uses collections to organize discovered items:

| Stage | Data Structure | Purpose |
|-------|---------------|---------|
| Input | `IList<PluginInfo>` | All discovered plugins |
| Grouping | `IGrouping<string, PluginInfo>` | Plugins grouped by GUID |
| Output | `Dictionary<string, PluginInfo>` | Selected plugins by GUID |

Sources: `[BepInEx.Core/Bootstrap/BaseChainloader.cs:121]()`

### Process Filtering

Each plugin can specify process filters via `BepInProcess` attributes (`Processes`). If a plugin specifies any process filters, it will only load if the current process name matches at least one filter. Plugins without process filters load in all processes.

```mermaid
graph TB
    Plugin["Plugin with Process Filters"]
    HasFilters{"Has Process<br/>Filters?"}
    MatchesProcess{"Matches Current<br/>Process?"}
    Skip["Skip Plugin"]
    Include["Include Plugin"]
    
    Plugin --> HasFilters
    HasFilters -->|No| Include
    HasFilters -->|Yes| MatchesProcess
    MatchesProcess -->|No| Skip
    MatchesProcess -->|Yes| Include
```
Sources: `[BepInEx.Core/Bootstrap/BaseChainloader.cs:72-83]`, `[BepInEx.Core/Contract/PluginInfo.cs:21-24]()`

### Incompatibility Detection

Plugins can declare incompatibilities with other plugins using the `BepInIncompatibility` attribute (`Incompatibilities`). During dependency resolution, the system checks if any incompatible plugins are present. If an incompatibility is detected, the plugin is excluded from loading and an error is logged.

Sources: `[BepInEx.Core/Bootstrap/BaseChainloader.cs:74]`, `[BepInEx.Core/Contract/PluginInfo.cs:31-35]()`

### BepInEx Version Validation

Each plugin targets a specific BepInEx version (`TargettedBepInExVersion`) based on the version of `BepInEx.Core` it was compiled against. The system validates that plugins target a compatible BepInEx version using `PluginTargetsWrongBepin`:

- **Major version** must match exactly (`CurrentAssemblyVersion.Major`)
- **Minor version** of plugin must not exceed current BepInEx minor version
- **Build number** is checked only if minor versions match

```mermaid
graph TB
    CheckMajor{"Major Version<br/>Matches?"}
    CheckMinor{"Plugin Minor ><br/>BepInEx Minor?"}
    CheckBuild{"Plugin Build ><br/>BepInEx Build?"}
    Compatible["Compatible"]
    Incompatible["Incompatible<br/>(Warning Only)"]
    
    CheckMajor -->|No| Incompatible
    CheckMajor -->|Yes| CheckMinor
    CheckMinor -->|Yes| Incompatible
    CheckMinor -->|No| CheckBuild
    CheckBuild -->|Yes| Incompatible
    CheckBuild -->|No| Compatible
```
Sources: `[BepInEx.Core/Bootstrap/BaseChainloader.cs:102-110]`

## Topological Sorting

After filtering, the remaining plugins are topologically sorted based on their dependencies. This ensures that each plugin loads after all its dependencies have been loaded.

### Algorithm Implementation

The topological sort uses a depth-first search (DFS) algorithm that detects cyclic dependencies. The algorithm is implemented in the `Utility.TopologicalSort` method.

```mermaid
graph TB
    Start["Start DFS"]
    Visit["Visit(node)"]
    CheckVisited{"visited.Contains(node)"}
    CheckSorted{"!sorted.Contains(node)"}
    CyclicDep["Cyclic Dependency<br/>Error"]
    MarkVisited["visited.Add(node)"]
    PushStack["stack.Push(node)"]
    VisitDeps["dependencySelector(node).Any(dep => !Visit(dep, stack))"]
    MarkSorted["sorted.Add(node)"]
    AddToResult["sorted_list.Add(node)"]
    PopStack["stack.Pop()"]
    Return["Return"]
    
    Start --> Visit
    Visit --> CheckVisited
    CheckVisited -->|Yes| CheckSorted
    CheckVisited -->|No| MarkVisited
    CheckSorted -->|Yes| Return
    CheckSorted -->|No| CyclicDep
    MarkVisited --> PushStack
    PushStack --> VisitDeps
    VisitDeps -->|false (all deps visited)| MarkSorted
    VisitDeps -->|true (dep fails or cycle)| CyclicDep
    MarkSorted --> AddToResult
    AddToResult --> PopStack
    PopStack --> Return
```
Sources: `[BepInEx.Core/Utility.cs:130-170]()`

The algorithm maintains three data structures:

| Data Structure | Type | Purpose |
|---------------|------|---------|
| `visited` | `HashSet<TNode>` | Tracks which nodes have been visited in the current DFS |
| `sorted` | `HashSet<TNode>` | Tracks which nodes have been fully processed |
| `sorted_list` | `List<TNode>` | The final sorted order (output) |
| `currentStack` | `Stack<TNode>` | Current path being explored (for cycle detection) |

Sources: `[BepInEx.Core/Utility.cs:133-140]()`

### Cyclic Dependency Detection

When a cyclic dependency is detected, `Utility.TopologicalSort` throws an exception containing the full cycle path constructed from `currentStack`.

Sources: `[BepInEx.Core/Utility.cs:141-144]()`

### Dependency Graph Construction

Before sorting, dependencies are extracted via `PluginInfo.Dependencies` (`BepInDependency`) to build the dependency graph structure passed into `Utility.TopologicalSort`.

```mermaid
graph LR
    subgraph "Dependency Graph Example"
        PluginA["Plugin A"]
        PluginB["Plugin B"]
        PluginC["Plugin C"]
        PluginD["Plugin D"]
        
        PluginD -->|depends on| PluginB
        PluginD -->|depends on| PluginC
        PluginC -->|depends on| PluginA
        PluginB -->|depends on| PluginA
    end
    
    subgraph "Load Order Result"
        Order["1. Plugin A<br/>2. Plugin B<br/>3. Plugin C<br/>4. Plugin D"]
    end
```
Sources: `[BepInEx.Core/Bootstrap/BaseChainloader.cs:73]`, `[BepInEx.Core/Contract/PluginInfo.cs:26-28]()`

## Dependency Validation

After topological sorting determines the load order, each plugin's dependencies are validated during the actual loading phase.

### Hard vs. Soft Dependencies

Dependencies are evaluated using `BepInDependency` metadata. Hard dependencies cause the dependent plugin to fail if the dependency is missing or invalid, whereas soft dependencies do not block loading if absent.

```mermaid
graph TB
    CheckDep["Check Dependency"]
    Exists{"Dependency<br/>Exists?"}
    CheckVersion{"Version<br/>Satisfies?"}
    IsHard{"Is Hard<br/>Dependency?"}
    LoadPlugin["Load Plugin"]
    SkipPlugin["Skip Plugin<br/>(Log Error)"]
    WarnVersion["Warn About Version"]
    
    CheckDep --> Exists
    Exists -->|No| IsHard
    Exists -->|Yes| CheckVersion
    IsHard -->|Yes| SkipPlugin
    IsHard -->|No| LoadPlugin
    CheckVersion -->|No| IsHard
    CheckVersion -->|Yes| LoadPlugin
```
Sources: `[BepInEx.Core/Bootstrap/BaseChainloader.cs:73]`, `[BepInEx.Core/Contract/PluginInfo.cs:26-28]()`

### Version Range Validation

Dependencies can specify version ranges using semantic versioning. The system checks if the loaded dependency version satisfies the required range before allowing dependent plugins to initialize.

Sources: `[BepInEx.Core/Bootstrap/BaseChainloader.cs:73]`, `[BepInEx.Core/Contract/PluginInfo.cs:26-28]()`

### Invalid Plugin Propagation

When a plugin fails to load due to missing dependencies, any other plugins that have a hard dependency on this invalid plugin will also fail to load, preventing cascading runtime errors.

```mermaid
graph TB
    PluginA["Plugin A<br/>(loads successfully)"]
    PluginB["Plugin B<br/>(missing dependency, fails)"]
    PluginC["Plugin C<br/>(hard dep on B)"]
    PluginD["Plugin D<br/>(soft dep on B)"]
    
    PluginA -->|loads| Success["✓ Loaded"]
    PluginB -->|fails| Invalid["✗ Invalid"]
    PluginC -->|hard dep| Invalid
    PluginD -->|soft dep| Success
```
Sources: `[BepInEx.Core/Bootstrap/BaseChainloader.cs:127]`

## Error Collection and Reporting

Throughout the dependency resolution process, errors are collected in `DependencyErrors` (`List<string>`) to provide a comprehensive log of all dependency-related failures.

Sources: `[BepInEx.Core/Bootstrap/BaseChainloader.cs:127]()`

## Key Data Structures

### PluginInfo

The `PluginInfo` class contains all metadata needed for dependency resolution:

```mermaid
classDiagram
    class PluginInfo {
        +BepInPlugin Metadata
        +IEnumerable~BepInDependency~ Dependencies
        +IEnumerable~BepInIncompatibility~ Incompatibilities
        +IEnumerable~BepInProcess~ Processes
        +Version TargettedBepInExVersion
        +string Location
        +object Instance
        +string TypeName
        +Save(BinaryWriter bw)
        +Load(BinaryReader br)
    }
    class BepInPlugin {
        +string GUID
        +string Name
        +Version Version
    }
    class BepInDependency {
        +string DependencyGUID
        +VersionRange VersionRange
        +DependencyFlags Flags
    }
    class BepInIncompatibility {
        +string IncompatibilityGUID
        +VersionRange VersionRange
    }
    class BepInProcess {
        +string ProcessName
    }
    
    PluginInfo "1" *-- "1" BepInPlugin : has
    PluginInfo "1" *-- "*" BepInDependency : has
    PluginInfo "1" *-- "*" BepInIncompatibility : has
    PluginInfo "1" *-- "*" BepInProcess : has
```
Sources: `[BepInEx.Core/Contract/PluginInfo.cs:13-117]()`

---

