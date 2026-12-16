<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRCT2/OpenRCT2 · page 7 Plugin System · fetched 2026-11-12 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- distribution/openrct2.d.ts
- src/openrct2-ui/scripting/ScViewport.hpp
- src/openrct2/core/FileWatcher.cpp
- src/openrct2/core/FileWatcher.h
- src/openrct2/libopenrct2.vcxproj
- src/openrct2/scripting/Duktape.hpp
- src/openrct2/scripting/HookEngine.cpp
- src/openrct2/scripting/HookEngine.h
- src/openrct2/scripting/Plugin.cpp
- src/openrct2/scripting/Plugin.h
- src/openrct2/scripting/ScriptEngine.cpp
- src/openrct2/scripting/ScriptEngine.h

</details>



The Plugin System provides a JavaScript-based extensibility framework that allows users to create custom modifications and extensions for OpenRCT2. The system uses the Duktape JavaScript engine to execute user-written scripts that can interact with game state, UI, and network functionality through a comprehensive API.

For information about the scripting API bindings and object interfaces, see [Plugin API Reference](#7.2). For guidance on creating plugins, see [Creating Plugins](#7.3).

## Architecture Overview

The plugin system is built around several core components that work together to provide a secure and flexible scripting environment:

```mermaid
graph TB
    subgraph "Core Components"
        SE["ScriptEngine<br/>Central coordinator"]
        DUK["DukContext<br/>JavaScript engine wrapper"]
        PM["PluginManager<br/>Plugin lifecycle"]
    end
    
    subgraph "Plugin Management"
        PLUGIN["Plugin<br/>Individual script instance"]
        META["PluginMetadata<br/>Plugin information"]
        TYPES["PluginType<br/>Local/Remote/Intransient"]
    end
    
    subgraph "Event System"
        HE["HookEngine<br/>Event subscription manager"]
        HOOKS["Hook<br/>Individual event handlers"]
        HOOKTYPES["HookType<br/>Event categories"]
    end
    
    subgraph "API Bindings"
        CTX["ScContext<br/>Core API"]
        MAP["ScMap<br/>World manipulation"]
        PARK["ScPark<br/>Park management"]
        UI["ScUi<br/>Interface control"]
    end
    
    subgraph "Storage & Persistence"
        SHARED["SharedStorage<br/>Cross-plugin data"]
        PARKSTORE["ParkStorage<br/>Per-park data"]
        CONFIG["Configuration<br/>Settings access"]
    end
    
    subgraph "Development Tools"
        FW["FileWatcher<br/>Hot reloading"]
        CONSOLE["ScConsole<br/>Debug output"]
        PROFILER["ScProfiler<br/>Performance monitoring"]
    end
    
    SE --> DUK
    SE --> PM
    SE --> HE
    PM --> PLUGIN
    PLUGIN --> META
    PLUGIN --> TYPES
    HE --> HOOKS
    HE --> HOOKTYPES
    SE --> CTX
    SE --> MAP
    SE --> PARK
    SE --> UI
    SE --> SHARED
    SE --> PARKSTORE
    SE --> CONFIG
    SE --> FW
    SE --> CONSOLE
    SE --> PROFILER
```

Sources: [src/openrct2/scripting/ScriptEngine.h:139-304](), [src/openrct2/scripting/Plugin.h:55-126](), [src/openrct2/scripting/HookEngine.h:77-101]()

## Plugin Types and Lifecycle

The system supports three distinct plugin types, each with different capabilities and execution contexts:

| Plugin Type | Description | Persistence | Network Behavior |
|-------------|-------------|-------------|-------------------|
| `Local` | Client-side only, no game state modification | Unloaded on park change | Not uploaded to clients |
| `Remote` | Server-side with client synchronization | Unloaded on park change | Uploaded to clients |
| `Intransient` | Persistent across park changes | Remains loaded | Application-wide scope |

### Plugin Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Registered: "RegisterPlugin(path)"
    Registered --> Loaded: "LoadPlugin()"
    Loaded --> Started: "StartPlugin()"
    Started --> Stopping: "StopPlugin()"
    Stopping --> Stopped: "Plugin cleanup"
    Stopped --> Loaded: "Reload"
    Loaded --> Unloaded: "UnloadPlugin()"
    Unloaded --> [*]
    
    Started --> Executing: "Hook events"
    Executing --> Started: "Return from hooks"
```

The `ScriptEngine` manages plugin lifecycle through these key methods:

- `RegisterPlugin()` - Discovers and registers plugin files
- `LoadPlugin()` - Compiles and validates plugin code
- `StartPlugin()` - Executes plugin main function
- `StopPlugin()` - Cleanly shuts down plugin execution

Sources: [src/openrct2/scripting/ScriptEngine.cpp:643-795](), [src/openrct2/scripting/Plugin.cpp:36-135]()

## Script Engine Components

The `ScriptEngine` class serves as the central coordinator for all plugin operations:

```mermaid
graph LR
    subgraph "ScriptEngine Core"
        INIT["Initialise()<br/>Setup API bindings"]
        REFRESH["RefreshPlugins()<br/>Scan for changes"]
        EXEC["ExecutePluginCall()<br/>Safe execution"]
    end
    
    subgraph "Plugin Management"
        LOAD["LoadPlugin()<br/>Compile & validate"]
        START["StartPlugin()<br/>Execute main()"]
        STOP["StopPlugin()<br/>Cleanup hooks"]
    end
    
    subgraph "Event Handling"
        HOOKS["_hookEngine<br/>HookEngine instance"]
        ACTIONS["_customActions<br/>Game actions"]
        INTERVALS["_intervals<br/>Timer callbacks"]
    end
    
    subgraph "Storage Systems"
        SHARED_STOR["_sharedStorage<br/>DukValue"]
        PARK_STOR["_parkStorage<br/>DukValue"]
        CONFIG_STOR["_configuration<br/>Settings"]
    end
    
    INIT --> LOAD
    REFRESH --> LOAD
    LOAD --> START
    START --> EXEC
    EXEC --> HOOKS
    EXEC --> ACTIONS
    EXEC --> INTERVALS
    EXEC --> SHARED_STOR
    EXEC --> PARK_STOR
    EXEC --> CONFIG_STOR
```

Key execution flow:
1. `Initialise()` sets up the Duktape context and API bindings
2. `RefreshPlugins()` scans for new/changed plugin files
3. `LoadPlugin()` compiles JavaScript and extracts metadata
4. `StartPlugin()` executes the plugin's main function
5. `ExecutePluginCall()` provides safe execution with error handling

Sources: [src/openrct2/scripting/ScriptEngine.h:181-304](), [src/openrct2/scripting/ScriptEngine.cpp:400-796]()

## Hook System

The `HookEngine` provides an event subscription system that allows plugins to respond to game events:

### Hook Types

The system defines multiple hook types for different event categories:

```mermaid
graph TD
    subgraph "Game State Hooks"
        ACTION_EXEC["action.execute<br/>Game action execution"]
        ACTION_QUERY["action.query<br/>Game action validation"]
        MAP_CHANGE["map.change<br/>Map modifications"]
        MAP_SAVE["map.save<br/>Park saving"]
    end
    
    subgraph "Timing Hooks"
        INTERVAL_TICK["interval.tick<br/>Game tick updates"]
        INTERVAL_DAY["interval.day<br/>Daily events"]
    end
    
    subgraph "Network Hooks"
        NET_CHAT["network.chat<br/>Chat messages"]
        NET_AUTH["network.authenticate<br/>Player authentication"]
        NET_JOIN["network.join<br/>Player connections"]
        NET_LEAVE["network.leave<br/>Player disconnections"]
    end
    
    subgraph "Entity Hooks"
        GUEST_GEN["guest.generation<br/>Guest spawning"]
        VEHICLE_CRASH["vehicle.crash<br/>Vehicle accidents"]
        RIDE_RATINGS["ride.ratings.calculate<br/>Ride rating computation"]
    end
```

### Hook Registration and Execution

Plugins subscribe to hooks using `context.subscribe()`:

```javascript
// Plugin registration example
context.subscribe("interval.tick", () => {
    // Execute on every game tick
});
```

The `HookEngine` manages hook execution through:
- `Subscribe()` - Registers plugin callbacks for specific hook types
- `Call()` - Executes all registered callbacks for a hook type
- `UnsubscribeAll()` - Removes all hooks for a plugin during shutdown

Sources: [src/openrct2/scripting/HookEngine.h:28-101](), [src/openrct2/scripting/HookEngine.cpp:40-176]()

## Plugin API Surface

The plugin API is exposed through global objects in the JavaScript context:

### Core API Objects

| Global Object | Purpose | Key Methods |
|---------------|---------|-------------|
| `context` | Core functionality | `executeAction()`, `subscribe()`, `getRandom()` |
| `map` | World manipulation | `getTile()`, `getAllEntities()`, `getSize()` |
| `park` | Park management | `cash`, `rating`, `name`, `entranceFee` |
| `network` | Multiplayer | `mode`, `numPlayers`, `getPlayer()` |
| `ui` | Interface control | `openWindow()`, `showError()`, `registerMenuItem()` |
| `console` | Debug output | `log()`, `clear()`, `executeLegacy()` |

### API Registration Process

The `ScriptEngine::Initialise()` method registers all API bindings:

```mermaid
sequenceDiagram
    participant SE as ScriptEngine
    participant DUK as DukContext
    participant API as API Objects
    
    SE->>DUK: Create JavaScript context
    SE->>API: Register type bindings
    Note over API: ScCheats::Register(ctx)<br/>ScMap::Register(ctx)<br/>ScPark::Register(ctx)...
    SE->>DUK: Create global objects
    Note over DUK: dukglue_register_global(ctx, obj, "name")
    SE->>SE: RegisterConstants()
    Note over SE: Setup TrackSlope, TrackBanking constants
```

Sources: [src/openrct2/scripting/ScriptEngine.cpp:400-484](), [distribution/openrct2.d.ts:20-67]()

## Hot Reloading

The plugin system supports automatic reloading of modified plugin files through the `FileWatcher` component:

### File Monitoring Architecture

```mermaid
graph TB
    subgraph "File System Monitoring"
        FW["FileWatcher<br/>Platform-specific watching"]
        WIN["Windows<br/>ReadDirectoryChangesW"]
        LINUX["Linux<br/>inotify"]
        MACOS["macOS<br/>FSEvents"]
    end
    
    subgraph "Change Detection"
        CHANGED["_changedPluginFiles<br/>Modified file queue"]
        MUTEX["_changedPluginFilesMutex<br/>Thread safety"]
        CHECK["DoAutoReloadPluginCheck()<br/>Periodic checking"]
    end
    
    subgraph "Reload Process"
        AUTO["AutoReloadPlugins()<br/>Process changes"]
        STOP["StopPlugin()<br/>Clean shutdown"]
        RELOAD["ReloadPlugin()<br/>Recompile & restart"]
    end
    
    FW --> WIN
    FW --> LINUX
    FW --> MACOS
    WIN --> CHANGED
    LINUX --> CHANGED
    MACOS --> CHANGED
    CHANGED --> MUTEX
    CHECK --> AUTO
    AUTO --> STOP
    STOP --> RELOAD
```

Hot reloading is enabled when:
- `Config::plugin.EnableHotReloading` is true
- Game is not in network mode (`NetworkGetMode() == NETWORK_MODE_NONE`)
- Plugin directory exists and is watchable

The system monitors the plugin directory and subdirectories, automatically recompiling and restarting plugins when `.js` files are modified.

Sources: [src/openrct2/scripting/ScriptEngine.cpp:798-848](), [src/openrct2/core/FileWatcher.h:30-80](), [src/openrct2/core/FileWatcher.cpp:127-266]()

## Storage Systems

The plugin system provides two persistent storage mechanisms:

### Shared Storage
- Cross-plugin data sharing
- Persisted in external JSON file
- Accessible via `context.sharedStorage`
- Shared across all OpenRCT2 instances

### Park Storage  
- Plugin-specific data tied to current park
- Stored within `.park` save files
- Accessible via `context.getParkStorage()`
- Isolated per plugin and per park

Both storage systems use the `Configuration` interface providing:
- `get(key)` / `set(key, value)` - Data access
- `has(key)` - Key existence checking  
- `getAll()` - Retrieve all data

Storage data is automatically serialized to/from JSON and supports JavaScript objects, arrays, primitives, but not functions or complex internal structures.

Sources: [src/openrct2/scripting/ScriptEngine.h:195-225](), [distribution/openrct2.d.ts:184-218]()

---

