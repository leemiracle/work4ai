<!-- source: DeepWiki mcp.deepwiki.com · repo BepInEx/BepInEx · extra page Plugin Discovery and Caching · fetched 2026-11-16 -->

# Plugin Discovery and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.Core/Bootstrap/TypeLoader.cs](BepInEx.Core/Bootstrap/TypeLoader.cs)
- [BepInEx.Core/Utility.cs](BepInEx.Core/Utility.cs)
- [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs](BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs)

</details>



## Purpose and Scope

This document explains how BepInEx discovers plugins and patchers from assemblies and caches their metadata to optimize startup performance via `BepInEx.Bootstrap.TypeLoader`. The discovery process scans directories for plugin assemblies, extracts metadata using Mono.Cecil, and stores it in a binary cache to avoid repeated scanning on subsequent launches.

For information about how discovered plugins are loaded and executed, see [Dependency Resolution](#3.2.2). For details on plugin attributes and metadata structure, see [Plugin Attributes and Metadata](#3.1.1).

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:1-184]()

---

## System Overview

The plugin discovery and caching system consists of three primary components:

1. **`TypeLoader`** - Core scanning and caching engine defined in `BepInEx.Core/Bootstrap/TypeLoader.cs`
2. **`ICacheable` Interface** - Contract for serializable metadata
3. **Hash-Based Validation** - Cache invalidation mechanism using MD5 hashes via `Utility.HashStream`

The system is used by both `BaseChainloader` (for regular plugins) and `AssemblyPatcher` (for patcher plugins) to discover their respective plugin types without loading assemblies into memory prematurely.

### Discovery and Caching Flow

```mermaid
flowchart TD
    Start["TypeLoader.FindPluginTypes<T>()"] --> ScanDir["Directory.GetFiles()"]
    ScanDir --> NextDll["Next DLL File"]
    NextDll --> ReadBytes["File.ReadAllBytes()"]
    ReadBytes --> ComputeHash["Utility.HashStream()"]
    ComputeHash --> CheckCache{"cache.TryGetValue()\n& Hash Matches?"}
    
    CheckCache -->|Yes| UseCached["Use Cached Metadata"]
    CheckCache -->|No| ReadCecil["AssemblyDefinition.ReadAssembly()"]
    
    ReadCecil --> ApplyFilter{"assemblyFilter()\nPasses?"}
    ApplyFilter -->|No| StoreEmpty["Store Empty List"]
    ApplyFilter -->|Yes| ScanTypes["ass.MainModule.Types"]
    
    ScanTypes --> ApplySelector["typeSelector()\nto Each Type"]
    ApplySelector --> CollectMetadata["Collect Metadata"]
    
    UseCached --> MoreDlls{"More DLLs?"}
    StoreEmpty --> MoreDlls
    CollectMetadata --> MoreDlls
    
    MoreDlls -->|Yes| NextDll
    MoreDlls -->|No| SaveCache["TypeLoader.SaveAssemblyCache()"]
    SaveCache --> ReturnResults["Return Dictionary<string, List<T>>"]
```

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:128-184](), [BepInEx.Core/Utility.cs:1-179]()

---

## TypeLoader Class

The `TypeLoader` class in [BepInEx.Core/Bootstrap/TypeLoader.cs]() is the central component for plugin discovery and caching.

### Key Static Members

| Member | Type | Purpose |
|--------|------|---------|
| `CecilResolver` | `DefaultAssemblyResolver` | Resolves assembly references during Cecil scanning |
| `ReaderParameters` | `ReaderParameters` | Default parameters for Cecil assembly reading |
| `SearchDirectories` | `HashSet<string>` | Additional directories for assembly resolution |
| `AssemblyResolve` | `AssemblyResolveEventHandler` | Event fired when type resolution fails |

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:56-81]()

### FindPluginTypes Method

The primary discovery method has the following signature:

```csharp
public static Dictionary<string, List<T>> FindPluginTypes<T>(
    string directory,
    Func<TypeDefinition, string, T> typeSelector,
    Func<AssemblyDefinition, bool> assemblyFilter = null,
    string cacheName = null
) where T : ICacheable, new()
```

**Parameters:**
- `directory` - Root path to scan for assemblies
- `typeSelector` - Function that converts a `TypeDefinition` to metadata type `T`, returns `null` if type should be skipped
- `assemblyFilter` - Optional quick filter to skip entire assemblies
- `cacheName` - Name of cache file; if `null`, caching is disabled

**Returns:** Dictionary mapping assembly file paths to lists of discovered plugin metadata.

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:128-133]()

---

## Discovery Process Details

### Step 1: Directory Scanning

The discovery process begins by recursively scanning the specified directory for all `.dll` files:

```csharp
foreach (var dll in Directory.GetFiles(Path.GetFullPath(directory), "*.dll", SearchOption.AllDirectories))
```

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:142]()

### Step 2: Hash Computation

For each assembly, the entire file is read into memory and an MD5 hash is computed:

```csharp
using var dllMs = new MemoryStream(File.ReadAllBytes(dll));
var hash = Utility.HashStream(dllMs);
hashes[dll] = hash;
```

The `Utility.HashStream` method processes the stream to compute the hash efficiently without excessive memory allocation.

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:145-147]()

### Step 3: Cache Lookup

If a cache name was provided, the system checks if a cached entry exists with a matching hash:

```csharp
if (cache != null && cache.TryGetValue(dll, out var cacheEntry))
    if (hash == cacheEntry.Hash)
    {
        result[dll] = cacheEntry.CacheItems;
        continue;
    }
```

If the hash matches, the cached metadata is used directly, skipping Cecil analysis entirely.

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:149-154]()

### Step 4: Cecil Assembly Reading

On a cache miss, the assembly is read using Mono.Cecil's `AssemblyDefinition`:

```csharp
using var ass = AssemblyDefinition.ReadAssembly(dllMs, ReaderParameters);
```

This reads the assembly metadata without loading it into the CLR, avoiding premature type initialization and dependency loading.

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:156]()

### Step 5: Assembly Filtering

If an assembly filter was provided, it determines whether the assembly should be examined:

```csharp
if (!assemblyFilter?.Invoke(ass) ?? false)
{
    result[dll] = new List<T>();
    continue;
}
```

This is used to quickly skip assemblies that don't reference BepInEx or don't contain relevant attributes.

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:159-163]()

### Step 6: Type Selection

Each type in the assembly's main module is passed to the type selector function:

```csharp
var matches = ass.MainModule.Types
                 .Select(t => typeSelector(t, dll))
                 .Where(t => t != null).ToList();
result[dll] = matches;
```

The type selector examines the type's attributes and base classes to determine if it represents a valid plugin, returning metadata if it does or `null` if it should be skipped.

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:165-168]()

### Type Selector Flow

```mermaid
flowchart TD
    TypeDef["TypeDefinition from Cecil"] --> CheckInterface{"type.IsInterface || type.IsAbstract?"}
    CheckInterface -->|Yes| ReturnNull1["Return null"]
    CheckInterface -->|No| CheckBase{"type.IsSubtypeOf()"}
    
    CheckBase -->|No| ReturnNull2["Return null"]
    CheckBase -->|AssemblyResolutionException| ReturnNull3["Return null"]
    CheckBase -->|Yes| ExtractAttr["BepInPluginInfoAttribute.FromCecilType()"]
    
    ExtractAttr --> ValidateGUID{"GUID Valid?"}
    ValidateGUID -->|No| LogWarn1["Log Warning"] --> ReturnNull4["Return null"]
    ValidateGUID -->|Yes| ValidateVersion{"Version Valid?"}
    ValidateVersion -->|No| LogWarn2["Log Warning"] --> ReturnNull5["Return null"]
    ValidateVersion -->|Yes| ExtractDeps["Extract Dependencies and Processes"]
    
    ExtractDeps --> CreateInfo["Create PluginMetadata / PluginInfo"]
    CreateInfo --> Return["Return Metadata"]
```

Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:28-90](), [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:66-114]()

---

## Caching System

### ICacheable Interface

The caching system requires metadata types to implement the `ICacheable` interface defined in `BepInEx.Core/Bootstrap/TypeLoader.cs`:

```csharp
public interface ICacheable
{
    void Save(BinaryWriter bw);
    void Load(BinaryReader br);
}
```

This interface defines how plugin metadata is serialized to and deserialized from binary format.

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:13-30]()

### CachedAssembly Structure

Cached data for each assembly is stored in a `CachedAssembly<T>` wrapper:

```csharp
public class CachedAssembly<T> where T : ICacheable
{
    public List<T> CacheItems { get; set; }
    public string Hash { get; set; }
}
```

The `Hash` field stores the MD5 hash of the assembly bytes, used to detect when the assembly has been modified.

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:32-47]()

### Cache Loading and Saving

The `LoadAssemblyCache<T>` and `SaveAssemblyCache<T>` methods handle disk persistence under `BepInEx/cache/` with the naming pattern `{cacheName}_typeloader.dat`. If caching is disabled via `EnableAssemblyCache`, `LoadAssemblyCache` returns `null` and `SaveAssemblyCache` is bypassed.

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:68-72](), [BepInEx.Core/Bootstrap/TypeLoader.cs:185-280]()

---

## Cecil Assembly Resolution

### Resolution Strategy

The `TypeLoader` configures a `DefaultAssemblyResolver` to handle assembly references during scanning:

```csharp
static TypeLoader()
{
    CecilResolver = new DefaultAssemblyResolver();
    ReaderParameters = new ReaderParameters { AssemblyResolver = CecilResolver };
    CecilResolver.ResolveFailure += CecilResolveOnFailure;
}
```

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:75-81]()

### Resolution Search Paths

When Cecil needs to resolve an assembly reference, `CecilResolveOnFailure` searches multiple directories:

1. `Paths.BepInExAssemblyDirectory`
2. `Paths.PluginPath`
3. `Paths.PatcherPluginPath`
4. `Paths.ManagedPath`
5. Any directories in `TypeLoader.SearchDirectories`

```csharp
var resolveDirs = new[]
{
    Paths.BepInExAssemblyDirectory,
    Paths.PluginPath,
    Paths.PatcherPluginPath,
    Paths.ManagedPath
}.Concat(SearchDirectories);
```

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:83-109]()

### Assembly Resolution Flow

```mermaid
flowchart LR
    AssemblyRef["AssemblyNameReference"] --> CecilResolve["TypeLoader.CecilResolveOnFailure()"]
    CecilResolve --> SearchBepInEx["Search BepInExAssemblyDirectory"]
    SearchBepInEx --> Found1{"Found?"}
    Found1 -->|Yes| Return1["Return AssemblyDefinition"]
    Found1 -->|No| SearchPlugin["Search PluginPath"]
    
    SearchPlugin --> Found2{"Found?"}
    Found2 -->|Yes| Return2["Return AssemblyDefinition"]
    Found2 -->|No| SearchPatcher["Search PatcherPluginPath"]
    
    SearchPatcher --> Found3{"Found?"}
    Found3 -->|Yes| Return3["Return AssemblyDefinition"]
    Found3 -->|No| SearchManaged["Search ManagedPath"]
    
    SearchManaged --> Found4{"Found?"}
    Found4 -->|Yes| Return4["Return AssemblyDefinition"]
    Found4 -->|No| CustomResolve["Fire AssemblyResolve Event"]
    
    CustomResolve --> Return5["Return Result or null"]
```

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:83-109]()

---

## Error Handling

### BadImageFormatException

When scanning encounters non-managed assemblies (native DLLs, corrupted files), it catches `BadImageFormatException` and logs at debug level:

```csharp
catch (BadImageFormatException e)
{
    Logger.Log(LogLevel.Debug,
               $"Skipping loading {dll} because it's not a valid .NET assembly. Full error: {e.Message}");
}
```

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:170-174]()

### AssemblyResolutionException

When examining a type's base class, if Cecil cannot resolve a referenced assembly, the type is silently skipped:

```csharp
catch (AssemblyResolutionException)
{
    return null;
}
```

Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:35-42]()

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:170-178](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:35-42]()

---

## System Integration Diagram

```mermaid
graph TB
    subgraph "Discovery Consumers"
        BaseChainloader["BaseChainloader"]
        AssemblyPatcher["AssemblyPatcher"]
    end
    
    subgraph "TypeLoader System"
        FindPluginTypes["TypeLoader.FindPluginTypes<T>()"]
        LoadCache["TypeLoader.LoadAssemblyCache<T>()"]
        SaveCache["TypeLoader.SaveAssemblyCache<T>()"]
        CecilResolver["TypeLoader.CecilResolveOnFailure()"]
        ReaderParams["TypeLoader.ReaderParameters"]
    end
    
    subgraph "Serialization"
        ICacheable["ICacheable Interface"]
        PluginInfo["PluginInfo"]
        CachedAssembly["CachedAssembly<T>"]
    end
    
    subgraph "Utilities"
        HashStream["Utility.HashStream()"]
        TryResolveDll["Utility.TryResolveDllAssembly()"]
    end
    
    subgraph "File System"
        PluginDir["Paths.PluginPath"]
        PatcherDir["Paths.PatcherPluginPath"]
        CacheDir["Paths.CachePath"]
    end
    
    BaseChainloader -->|"DiscoverPluginsFrom()"| FindPluginTypes
    BaseChainloader -->|"ToPluginInfo, HasBepinPlugins"| FindPluginTypes
    AssemblyPatcher -->|"AddPatchersFromDirectory()"| FindPluginTypes
    AssemblyPatcher -->|"ToPatcherPlugin, HasPatcherPlugins"| FindPluginTypes
    
    FindPluginTypes --> LoadCache
    FindPluginTypes --> SaveCache
    FindPluginTypes --> ReaderParams
    FindPluginTypes --> HashStream
    
    ReaderParams --> CecilResolver
    CecilResolver --> TryResolveDll
    
    LoadCache --> CacheDir
    SaveCache --> CacheDir
    FindPluginTypes --> PluginDir
    FindPluginTypes --> PatcherDir
    
    PluginInfo -.->|implements| ICacheable
    SaveCache -.->|serializes| ICacheable
    LoadCache -.->|deserializes| ICacheable
    LoadCache --> CachedAssembly
```

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:197-211](), [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:131-222]()

---

