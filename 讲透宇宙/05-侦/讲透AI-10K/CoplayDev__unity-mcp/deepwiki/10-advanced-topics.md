<!-- source: DeepWiki mcp.deepwiki.com · repo CoplayDev/unity-mcp · page 10 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Clients/Configurators/OpenCodeConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/OpenCodeConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/OpenCodeConfigurator.cs.meta](MCPForUnity/Editor/Clients/Configurators/OpenCodeConfigurator.cs.meta)
- [MCPForUnity/Editor/Helpers/ComponentOps.cs](MCPForUnity/Editor/Helpers/ComponentOps.cs)
- [MCPForUnity/Editor/Helpers/McpLogRecord.cs](MCPForUnity/Editor/Helpers/McpLogRecord.cs)
- [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs](MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs)
- [MCPForUnity/Editor/Tools/ManageScriptableObject.cs](MCPForUnity/Editor/Tools/ManageScriptableObject.cs)
- [MCPForUnity/Runtime/Helpers/UnityObjectIdCompat.cs](MCPForUnity/Runtime/Helpers/UnityObjectIdCompat.cs)
- [MCPForUnity/Runtime/Helpers/UnityObjectIdCompat.cs.meta](MCPForUnity/Runtime/Helpers/UnityObjectIdCompat.cs.meta)

</details>





This page covers deep technical topics for advanced users and contributors who need to understand the system's internal mechanisms for extending or debugging functionality. Topics include serialization internals, component resolution, domain reload handling, cross-thread dispatch, telemetry architecture, and secure storage.

For general development guidance, see [Development Guide](#8). For operational deployment concerns, see [Deployment and Operations](#9).

---

## Serialization System

The `GameObjectSerializer` provides reflection-based serialization of Unity GameObjects and Components, with optimizations for Edit Mode and performance-critical reflection operations.

### Reflection Caching Mechanism

The serializer caches reflection metadata to avoid repeated expensive reflection calls during Component serialization:

**GameObjectSerializer Metadata Cache Flow**

```mermaid
graph TB
    subgraph "SerializationEntry"
        GCS["GameObjectSerializer.GetComponentData()"]
    end
    
    subgraph "CacheLayer"
        MetadataCache["_metadataCache<br/>Dictionary&lt;Tuple&lt;Type, bool&gt;, CachedMetadata&gt;"]
        CacheKey["CacheKey:<br/>(componentType, includeNonPublicSerializedFields)"]
    end
    
    subgraph "MetadataDiscovery"
        HierarchyTraversal["HierarchyTraversal:<br/>MonoBehaviour → BaseType → object"]
        PropertyDiscovery["PropertyInfo Discovery<br/>BindingFlags.Public | Instance | DeclaredOnly"]
        FieldDiscovery["FieldInfo Discovery<br/>Public + [SerializeField] NonPublic"]
    end
    
    subgraph "CachedResult"
        CachedMetadata["CachedMetadata:<br/>SerializableProperties[]<br/>SerializableFields[]"]
    end
    
    GCS -->|"1. Check cache"| MetadataCache
    MetadataCache -->|"Cache miss"| CacheKey
    CacheKey --> HierarchyTraversal
    HierarchyTraversal --> PropertyDiscovery
    HierarchyTraversal --> FieldDiscovery
    PropertyDiscovery --> CachedMetadata
    FieldDiscovery --> CachedMetadata
    CachedMetadata -->|"Store in cache"| MetadataCache
    MetadataCache -->|"2. Use cached metadata"| GCS
```

**Key Implementation Details:**

- **Cache Key Structure**: The cache uses `Tuple<Type, bool>` as the key, where the boolean flag controls whether non-public `[SerializeField]` fields are included.
- **Hierarchy Traversal**: The system walks from the component type up to `MonoBehaviour`, collecting only `DeclaredOnly` members at each level to avoid duplicates.
- **Field Filtering**: Public fields are always included; non-public fields require `[SerializeField]` attribute and the `includeNonPublicSerializedFields` flag.

**Sources:** [MCPForUnity/Editor/Helpers/GameObjectSerializer.cs:102-115](), [MCPForUnity/Editor/Helpers/GameObjectSerializer.cs:229-291]()

---

### Custom JSON Converters

The system utilizes specialized `JsonConverter` implementations in `UnityTypeConverters.cs` to handle Unity's native types, which often contain circular references or internal state that standard serializers cannot handle.

**Unity Type Converters Registry**

```mermaid
graph LR
    subgraph "JsonSerializerSettings"
        Settings["Newtonsoft.Json Settings"]
        Converters["Converters List"]
    end
    
    subgraph "UnityTypeConverters.cs"
        Vector3Conv["Vector3Converter"]
        Vector2Conv["Vector2Converter"]
        QuaternionConv["QuaternionConverter"]
        ColorConv["ColorConverter"]
        RectConv["RectConverter"]
        BoundsConv["BoundsConverter"]
    end
    
    Settings --> Converters
    Converters --> Vector3Conv
    Converters --> Vector2Conv
    Converters --> QuaternionConv
    Converters --> ColorConv
    Converters --> RectConv
    Converters --> BoundsConv
```

**Converter Responsibilities:**

- **Vector/Quaternion/Color/Rect/Bounds**: Serialize as JSON objects with named fields (e.g., `{x, y, z}`) to ensure readability for AI models [MCPForUnity/Runtime/Serialization/UnityTypeConverters.cs:12-174]().
- **Array Support**: `ReadJson` implementations often support both object and array formats (e.g., `[0, 1, 0]`) for flexibility [MCPForUnity/Runtime/Serialization/UnityTypeConverters.cs:29-30]().

For details, see [Serialization System](#10.1).

**Sources:** [MCPForUnity/Runtime/Serialization/UnityTypeConverters.cs:1-180](), [MCPForUnity/Editor/Helpers/GameObjectSerializer.cs:516-543]()

---

## Component Resolution

The `ComponentResolver` provides type resolution with fuzzy matching for component names and property names, enabling natural language inputs from AI clients.

### Assembly Prioritization
The resolver prioritizes assemblies to ensure that user-defined components (Player) are found before internal Editor-only utilities. It caches these results to maintain high performance during scene traversals. `UnityReflect` also implements an `InvalidateCache` mechanism hooked into `AssemblyReloadEvents.afterAssemblyReload` [MCPForUnity/Editor/Tools/UnityReflect.cs:63-76]().

For details, see [Component Resolution](#10.2).

**Sources:** [MCPForUnity/Editor/Tools/UnityReflect.cs:19-99]()

---

## Domain Reload Handling

Unity performs domain reloads when scripts are recompiled, destroying all non-serialized state. The MCP bridge implements reload-resilient mechanisms to maintain connectivity.

### Bridge Resume Logic
Both Stdio and HTTP transports implement reload handlers. `StdioBridgeReloadHandler` uses `EditorPrefs` to persist the `ResumeStdioAfterReload` flag [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:61-61](), while `HttpBridgeReloadHandler` uses `SessionState` for the `ResumeHttpAfterReload` flag [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:21-21]().

For details, see [Domain Reload Handling](#10.3).

**Sources:** [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:31-131](), [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:14-126]()

---

## Editor Preferences Management

The system centralizes configuration in `EditorPrefs` using the `EditorPrefKeys` constants.

### Configuration Cache
To avoid the overhead of constant string-based lookups, the system uses the `EditorConfigurationCache`. This cache is essential for performance-sensitive areas like `McpLogRecord` [MCPForUnity/Editor/Helpers/McpLogRecord.cs:19-25]().

For details, see [Editor Preferences Management](#10.4).

**Sources:** [MCPForUnity/Editor/Helpers/McpLogRecord.cs:11-35]()

---

## Cross-Thread Dispatch

Unity's API can only be called from the main thread. The `TransportCommandDispatcher` ensures all commands execute on the main thread regardless of which transport receives them.

### TransportCommandDispatcher Queue Architecture

```mermaid
graph TB
    subgraph "Background_Thread"
        StdioBridge["StdioBridgeHost<br/>(Background)"]
        WSTransport["WebSocketTransport<br/>(Background)"]
    end
    
    subgraph "TransportCommandDispatcher"
        PendingDict["Pending Dictionary<br/>Dictionary&lt;string, PendingCommand&gt;"]
        SyncContext["_mainThreadContext<br/>SynchronizationContext"]
    end
    
    subgraph "Unity_Main_Thread"
        EditorUpdate["EditorApplication.update"]
        ProcessQueue["ProcessQueue()"]
        Execute["CommandRegistry.HandleCommand()"]
    end
    
    StdioBridge -->|"ExecuteCommandJsonAsync"| PendingDict
    WSTransport -->|"ExecuteCommandJsonAsync"| PendingDict
    PendingDict -->|"RequestMainThreadPump"| SyncContext
    SyncContext -->|"Post"| EditorUpdate
    EditorUpdate --> ProcessQueue
    ProcessQueue --> Execute
```

**Key Implementation Details:**
- **SynchronizationContext**: Uses `SynchronizationContext.Current` captured on load to post callbacks back to the main thread [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:73-73]().
- **Update Hook**: Subscribes to `EditorApplication.update` to process the command queue every frame [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:83-84]().

For details, see [Cross-Thread Dispatch](#10.5).

**Sources:** [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:21-120]()

---

## C# Parsing and Editing

The `script_apply_edits` tool implements sophisticated anchor matching for C# code insertions. It uses a custom lexer (`_iter_csharp_tokens`) and brace depth analysis to ensure that code is inserted into the correct scope.

The `ManageScriptableObject` tool also demonstrates how to apply patches to existing ScriptableObjects using Unity's native `SerializedObject`/`SerializedProperty` paths, which is generally preferred over reflection for robust serialization [MCPForUnity/Editor/Tools/ManageScriptableObject.cs:19-20](). This approach ensures that changes are properly tracked by Unity's serialization system and Undo/Redo functionality.

For details, see [C# Parsing and Editing](#10.6).

**Sources:** [MCPForUnity/Editor/Tools/ManageScriptableObject.cs:19-20]()

---

## Telemetry System

The `McpLogRecord` system provides structured logging of all tool calls, including timestamps, durations, and parameter payloads [MCPForUnity/Editor/Helpers/McpLogRecord.cs:37-50]().

### Log Rotation
To prevent log files from consuming excessive disk space, the system implements a `RotateIfNeeded` method that truncates logs once they exceed 1MB [MCPForUnity/Editor/Helpers/McpLogRecord.cs:16-16](), [MCPForUnity/Editor/Helpers/McpLogRecord.cs:99-115]().

For details, see [Telemetry System](#10.7).

**Sources:** [MCPForUnity/Editor/Helpers/McpLogRecord.cs:11-115]()

---

## Unity Version Compatibility

The system maintains compatibility from Unity 2021.3 through Unity 6 using a shim-based approach and assembly definition constraints.

### Assembly Definitions
The project uses `.asmdef` files to manage dependencies. `MCPForUnity.Editor` depends on `MCPForUnity.Runtime` [MCPForUnity/Editor/MCPForUnity.Editor.asmdef:4-6]() and uses `versionDefines` to conditionally enable features like `UNITY_VFX_GRAPH` [MCPForUnity/Editor/MCPForUnity.Editor.asmdef:17-23]().

### Compatibility Shims
The system uses `UnityAssembliesCompat` [MCPForUnity/Editor/Tools/UnityReflect.cs:86-86]() and other shims to provide unified wrappers for APIs that changed between Unity versions. For example, `UnityObjectIdCompat` handles the `InstanceID` to `EntityId` migration in Unity 6.5+ [MCPForUnity/Runtime/Helpers/UnityObjectIdCompat.cs:11-17](). It provides `GetInstanceIDCompat` and `InstanceIDToObjectCompat` to abstract away these version-specific changes [MCPForUnity/Runtime/Helpers/UnityObjectIdCompat.cs:25-72]().

For details, see [Unity Version Compatibility](#10.8).

**Sources:** [MCPForUnity/Editor/MCPForUnity.Editor.asmdef:1-25](), [MCPForUnity/Runtime/MCPForUnity.Runtime.asmdef:1-14](), [MCPForUnity/Editor/Tools/UnityReflect.cs:86-86](), [MCPForUnity/Runtime/Helpers/UnityObjectIdCompat.cs:11-72]()

---

## Secure Key Store

The `SecureKeyStore` system provides a unified interface for storing AI provider API keys (fal.ai, Tripo, Meshy, etc.) at rest. It utilizes OS-native credential stores like macOS Keychain and Windows Credential Manager.

For details, see [Secure Key Store](#10.9).

---

## Preflight Guard System

The server-side `preflight()` guard protects tools from running during sensitive Editor states such as compilation or asset importing. It integrates with the `EditorStateCache` which maintains a readiness snapshot updated via Editor callbacks [MCPForUnity/Editor/Services/EditorStateCache.cs:13-18]().

For details, see [Preflight Guard System](#10.10).

**Sources:** [MCPForUnity/Editor/Services/EditorStateCache.cs:1-18]()

---

