<!-- source: DeepWiki mcp.deepwiki.com · repo heroiclabs/nakama · page 3 Runtime Environment · fetched 2026-11-12 -->

# Runtime Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- server/runtime.go
- server/runtime_go.go
- server/runtime_go_nakama.go
- server/runtime_javascript.go
- server/runtime_javascript_init.go
- server/runtime_javascript_nakama.go
- server/runtime_lua.go
- server/runtime_lua_nakama.go

</details>



The Runtime Environment is a core component of the Nakama server that enables developers to extend server functionality by writing custom server-side code. It provides the capability to implement backend game logic, custom API endpoints, and integrations with external services. The runtime system supports multiple languages—Lua, JavaScript/TypeScript, and Go—offering flexibility to developers with different language preferences or performance needs.

## Overview

Nakama's runtime system acts as the execution platform for your custom code modules, bridging your logic with Nakama's core backend infrastructure. It manages the lifecycle of loaded scripts/plugins, dispatches incoming requests to registered functions, and provides an API surface exposing Nakama's core services such as storage, authentication, matches, leaderboards, and social graph.

The runtime environment is managed by a central **Runtime Manager** that orchestrates multiple language runtimes. Each runtime hosts one or more loaded modules, which register specific callback functions triggered on API calls, real-time messages, or server events.

```mermaid
flowchart TD
    Client["Game Clients"] -->|API Requests| Nakama["Nakama Server"]
    
    subgraph "Runtime Environment"
        Nakama --> RuntimeManager["Runtime Manager"]
        RuntimeManager --> LuaRT["Lua Runtime"]
        RuntimeManager --> JsRT["JavaScript Runtime"]
        RuntimeManager --> GoRT["Go Runtime"]
        
        LuaRT --> LuaNakama["RuntimeLuaNakamaModule"]
        JsRT --> JsNakama["RuntimeJavascriptNakamaModule"]
        GoRT --> GoNakama["RuntimeGoNakamaModule"]
    end
    
    subgraph "Server Core Services"
        RuntimeManager --> CoreAPI["Core API"]
        CoreAPI --> Storage["Storage"]
        CoreAPI --> Auth["Authentication"]
        CoreAPI --> Matches["Match System"]
        CoreAPI --> Social["Social Graph"]
        CoreAPI --> Leaderboards["Leaderboards"]
        CoreAPI --> Satori["Satori Integration"]
    end
    
    subgraph "Code Extensions"
        LuaRT -.-> RPCFunctions["RPC Functions"]
        JsRT -.-> Hooks["Runtime Hooks"]
        GoRT -.-> MatchHandlers["Match Handlers"]
    end
```

Sources:  
- [server/runtime.go:39-48]()  
- [server/runtime_lua_nakama.go:62-132]()  
- [server/runtime_javascript_nakama.go:59-123]()  
- [server/runtime_go_nakama.go:42-95]()  
- [internal/satori/satori.go:40-62]()

## Supported Runtime Languages

### Lua Runtime

Lua is a lightweight, embedded scripting language favored for its simple syntax and small footprint. Nakama embeds a Lua VM based on gopher-lua, enhanced for game backend use. Your Lua modules load as `.lua` files, register callbacks, and execute with access to Nakama's APIs.

```mermaid
classDiagram
    class RuntimeLuaNakamaModule {
        +logger: *zap.Logger
        +db: *sql.DB
        +config: Config
        +socialClient: *social.Client
        +leaderboardCache: LeaderboardCache
        +rankCache: LeaderboardRankCache
        +localCache: *RuntimeLuaLocalCache
        +satori: runtime.Satori
        +Loader(l *lua.LState) int
        +registerRPC(l *lua.LState) int
        +registerReqBefore(l *lua.LState) int
        +registerReqAfter(l *lua.LState) int
        +registerRTBefore(l *lua.LState) int
        +registerRTAfter(l *lua.LState) int
        +registerShutdown(l *lua.LState) int
        +runOnce(l *lua.LState) int
    }
    
    class RuntimeProviderLua {
        +logger: *zap.Logger
        +db: *sql.DB
        +stdLibs: map[string]lua.LGFunction
        +poolCh: chan *RuntimeLua
        +maxCount: uint32
        +Rpc(ctx context.Context, id string, ...) (string, error, codes.Code)
        +BeforeRt(ctx context.Context, id string, ...) (*rtapi.Envelope, error)
        +AfterRt(ctx context.Context, id string, ...) error
        +Shutdown(ctx context.Context) error
    }
    
    RuntimeProviderLua --> RuntimeLuaNakamaModule : uses
```

Sources:  
- [server/runtime_lua_nakama.go:62-132]()  
- [server/runtime_lua_nakama.go:522-537]()  
- [server/runtime_lua.go:89-114]()

### JavaScript Runtime

The JavaScript/TypeScript runtime allows the use of modern JavaScript features and optionally TypeScript for type safety. It runs on Goja, a pure Go ECMAScript engine. This runtime loads your `index.js` (entry point) and supporting JS modules, initializes them, and executes registered callbacks.

```mermaid
classDiagram
    class RuntimeJavascriptNakamaModule {
        +ctx: context.Context
        +logger: *zap.Logger
        +config: Config
        +db: *sql.DB
        +protojsonMarshaler: *protojson.MarshalOptions
        +protojsonUnmarshaler: *protojson.UnmarshalOptions
        +localCache: *RuntimeJavascriptLocalCache
        +satori: runtime.Satori
        +Constructor(r *goja.Runtime) (*goja.Object, error)
        +mappings(r *goja.Runtime) map[string]func(goja.FunctionCall) goja.Value
        +satoriConstructor(r *goja.Runtime) (*goja.Object, error)
    }
    
    class RuntimeProviderJS {
        +logger: *zap.Logger
        +db: *sql.DB
        +config: Config
        +version: string
        +poolCh: chan *RuntimeJS
        +maxCount: uint32
        +Rpc(ctx context.Context, id string, ...) (string, error, codes.Code)
        +BeforeRt(ctx context.Context, id string, ...) (*rtapi.Envelope, error)
        +AfterRt(ctx context.Context, id string, ...) error
        +Shutdown(ctx context.Context) error
    }
    
    RuntimeProviderJS --> RuntimeJavascriptNakamaModule : uses
```

Sources:  
- [server/runtime_javascript_nakama.go:59-123]()  
- [server/runtime_javascript_nakama.go:125-143]()  
- [server/runtime_javascript.go:47-62]()  
- [server/runtime_javascript.go:151-176]()

### Go Runtime

The Go runtime enables writing native Go plugins compiled as `.so` files and loaded dynamically at server startup. This runtime offers the maximum performance and allows deep integration with Nakama's internals, using interfaces defined in Nakama's runtime package.

```mermaid
classDiagram
    class RuntimeGoNakamaModule {
        +logger: *zap.Logger
        +db: *sql.DB
        +config: Config
        +socialClient: *social.Client
        +leaderboardCache: LeaderboardCache
        +leaderboardRankCache: LeaderboardRankCache
        +storageIndex: StorageIndex
        +satori: runtime.Satori
        +fleetManager: runtime.FleetManager
        +AuthenticateApple(ctx context.Context, token, username string, create bool) (string, string, bool, error)
        +AuthenticateCustom(ctx context.Context, id, username string, create bool) (string, string, bool, error)
        +StorageRead(ctx context.Context, ...) ([]*api.StorageObject, error)
        +StorageWrite(ctx context.Context, ...) ([]*api.StorageObject, error)
    }
    
    class RuntimeGoInitializer {
        +logger: runtime.Logger
        +db: *sql.DB
        +node: string
        +version: string
        +env: map[string]string
        +nk: runtime.NakamaModule
        +config: Config
        +RegisterRpc(id string, fn func(...)) error
        +RegisterBeforeRt(id string, fn func(...)) error
        +RegisterAfterRt(id string, fn func(...)) error
        +RegisterMatch(name string, fn func(...)) error
        +RegisterShutdown(fn func(...)) error
        +RegisterStorageIndexFilter(indexName string, fn func(...)) error
    }
    
    RuntimeGoInitializer --> RuntimeGoNakamaModule : uses
```

Sources:  
- [server/runtime_go_nakama.go:42-95]()  
- [server/runtime_go.go:42-81]()  
- [server/runtime_go.go:106-112]()

## Runtime Execution Flow

Nakama manages execution of custom code via a layered hook and callback system, allowing runtime modules to hook into the request lifecycle or handle specific server events such as matchmaking, tournaments, or leaderboards.

```mermaid
sequenceDiagram
    participant Client as "Game Client"
    participant API as "API Server"
    participant Runtime as "Runtime Manager"
    participant Before as "Before Hooks"
    participant Core as "Core Logic"
    participant After as "After Hooks"
    
    Client->>API: Request (RPC, API call, etc.)
    API->>Runtime: Process Request
    
    opt Before Hook Registered
        Runtime->>Before: Execute Before Hook
        alt Hook modifies request
            Before-->>Runtime: Modified Request
        else Hook rejects request
            Before-->>Runtime: Error Response
            Runtime-->>API: Error Response
            API-->>Client: Error Response
        end
    end
    
    Runtime->>Core: Execute Core Logic
    Core-->>Runtime: Response
    
    opt After Hook Registered
        Runtime->>After: Execute After Hook
        alt Hook modifies response
            After-->>Runtime: Modified Response
        end
    end
    
    Runtime-->>API: Final Response
    API-->>Client: Response to Client
```

Sources:  
- [server/runtime.go:339-414]()  
- [server/runtime_lua_nakama.go:360-403]()  
- [server/runtime_javascript_init.go:104-110]()

## Module Loading and Initialization

### Lua Module Loading

At server startup, Nakama scans configured runtime directories for `.lua` files. These modules are loaded into memory and their code executed in the Lua VM, registering callback functions (e.g., RPCs, hooks, match handlers).

```mermaid
flowchart TD
    Start["Server Startup"] --> ScanDir["Scan Runtime Directory"]
    ScanDir --> LoadLua["Load .lua Files"]
    LoadLua --> ExecCode["Execute Lua Module Code"]
    ExecCode --> RegisterCallbacks["Register Callbacks:
    - RPC Functions
    - Before/After Hooks
    - Match Handlers"]
    RegisterCallbacks --> Ready["Runtime Ready"]
```

Sources:  
- [server/runtime_lua.go:117-123]()  
- [server/runtime_lua.go:331-534]()

### JavaScript Module Loading

For JavaScript/TypeScript, Nakama loads the `index.js` entry point and supporting modules, parses the code, and calls the exported `InitModule()` function to register callbacks. Global variables can be frozen to prevent modification.

```mermaid
flowchart TD
    Start["Server Startup"] --> ScanDir["Scan Runtime Directory"]
    ScanDir --> LoadJS["Load index.js and Modules"]
    LoadJS --> ParseJS["Parse JavaScript Code"]
    ParseJS --> CallInit["Call InitModule()"]
    CallInit --> RegisterCallbacks["Register Callbacks:
    - RPC Functions
    - Before/After Hooks
    - Match Handlers"]
    RegisterCallbacks --> FreezeGlobals["Freeze Global Variables"]
    FreezeGlobals --> Ready["Runtime Ready"]
```

Sources:  
- [server/runtime_javascript.go:46-62]()  
- [server/runtime_javascript_init.go:29-31]()  
- [server/runtime_javascript.go:179-186]()

### Go Module Loading

Go plugins are compiled shared objects loaded dynamically by Nakama. During initialization, Nakama looks up an exported `InitModule` symbol and calls it, allowing the module to register its RPCs, hooks, match handlers, and other callbacks.

```mermaid
flowchart TD
    Start["Server Startup"] --> ScanDir["Scan Runtime Directory"]
    ScanDir --> LoadSO["Load .so Plugin Files"]
    LoadSO --> LookupInit["Lookup InitModule Symbol"]
    LookupInit --> CallInit["Call InitModule()"]
    CallInit --> Register["Register:
    - RPC Functions
    - Before/After Hooks
    - Match Handlers"]
    Register --> Ready["Runtime Ready"]
```

Sources:  
- [server/runtime_go.go:42-81]()  
- [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:37-43]()

## Runtime Context and Environment

Your runtime code executes with a context enriched with information about the request and environment. This context provides access to server configuration, request metadata, user identity, session info, and match-specific data if relevant.

| Context Key               | Description                                                  |
|---------------------------|--------------------------------------------------------------|
| `RUNTIME_CTX_ENV`          | Environment variables from server configuration               |
| `RUNTIME_CTX_MODE`         | Execution mode (e.g., "rpc", "before", "after", "match")      |
| `RUNTIME_CTX_NODE`         | Server node ID where the code is executing                     |
| `RUNTIME_CTX_VERSION`      | Nakama server version                                         |
| `RUNTIME_CTX_HEADERS`      | HTTP headers from incoming API request                        |
| `RUNTIME_CTX_QUERY_PARAMS` | Query parameters from the request URL                         |
| `RUNTIME_CTX_USER_ID`      | ID of user making the request                                 |
| `RUNTIME_CTX_USERNAME`     | Username of user                                              |
| `RUNTIME_CTX_VARS`         | Session variables                                              |
| `RUNTIME_CTX_USER_SESSION_EXP` | Session expiry time in seconds                              |
| `RUNTIME_CTX_SESSION_ID`   | Session identifier                                           |
| `RUNTIME_CTX_LANG`         | Language code set by the client                               |
| `RUNTIME_CTX_CLIENT_IP`    | IP address of the client                                      |
| `RUNTIME_CTX_CLIENT_PORT`  | Port number of the client                                     |
| `RUNTIME_CTX_MATCH_ID`     | Active match identifier for authoritative multiplayer matches |
| `RUNTIME_CTX_MATCH_NODE`   | Node running the authoritative match                           |
| `RUNTIME_CTX_MATCH_LABEL`  | Labels associated with the match                              |
| `RUNTIME_CTX_MATCH_TICK_RATE` | Tick rate of the authoritative match                        |

Sources:  
- [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:102-160]()  
- [server/runtime_lua_nakama.go:635-638]()

## Runtime Registration Functions

Custom code must register functions to be called by Nakama during specific operations. These include:

| Registration Function         | Purpose                                  |
|------------------------------|------------------------------------------|
| `registerRpc`                | Register an RPC (remote procedure call) |
| `registerReqBefore` / `registerRtBefore` | Before-hook for HTTP or realtime request |
| `registerReqAfter` / `registerRtAfter`   | After-hook for HTTP or realtime request  |
| `registerMatchmakerMatched`  | Callback when matchmaker finds matches  |
| `registerTournamentEnd`      | Callback when tournaments end           |
| `registerTournamentReset`    | Callback when tournaments reset         |
| `registerLeaderboardReset`   | Callback when leaderboards reset        |
| `registerShutdown`           | Callback for server shutdown             |
| `registerMatch`              | Register authoritative match handlers   |
| `registerStorageIndex`       | Register storage index for optimized queries |
| `registerStorageIndexFilter` | Register filters used in storage indices  |
| `registerMatchmakerOverride`| Override default matchmaker logic        |

```mermaid
flowchart TD
    subgraph "Runtime Registration"
        RegisterRPC["registerRpc()"]
        RegisterHooks["registerReqBefore()/registerReqAfter()
                      registerRtBefore()/registerRtAfter()"]
        RegisterEvents["registerMatchmakerMatched()
                       registerTournamentEnd()
                       registerTournamentReset()
                       registerLeaderboardReset()
                       registerShutdown()"]
        RegisterStorage["registerStorageIndex()
                        registerStorageIndexFilter()"]
        RegisterMatch["registerMatch()"]
        RegisterMatchmaker["registerMatchmakerOverride()"]
    end
    
    subgraph "Runtime Execution"
        RPCExecution["RPC Function Execution"]
        HookExecution["Before/After Hook Execution"]
        EventExecution["Event Handler Execution"]
        MatchExecution["Match Handler Execution"]
        StorageExecution["Storage Filter Execution"]
        MatchmakerExecution["Matchmaker Override Execution"]
    end
    
    RegisterRPC --> RPCExecution
    RegisterHooks --> HookExecution
    RegisterEvents --> EventExecution
    RegisterMatch --> MatchExecution
    RegisterStorage --> StorageExecution
    RegisterMatchmaker --> MatchmakerExecution
```

Sources:  
- [server/runtime_lua_nakama.go:334-597]()  
- [server/runtime_javascript_init.go:102-179]()  
- [server/runtime_go.go:106-112]()

## Nakama Module API

Each runtime exposes a Nakama module API that wraps Nakama's backend functionality, enabling custom code full access to server features such as authentication, storage, matchmaking, leaderboards, notifications, parties, wallet, tournament, and more.

```mermaid
classDiagram
    class NakamaModule {
        +Authenticate Methods
        +Account Methods
        +Friends Methods
        +Groups Methods
        +Leaderboard Methods
        +Match Methods
        +Notification Methods
        +Storage Methods
        +Tournament Methods
        +Wallet Methods
        +Utils Methods
        +Metrics Methods
        +Satori Methods
        +Party Methods
    }
    
    class AuthenticateMethods {
        +authenticateApple()
        +authenticateCustom()
        +authenticateDevice()
        +authenticateEmail()
        +authenticateFacebook()
        +authenticateFacebookInstantGame()
        +authenticateGameCenter()
        +authenticateGoogle()
        +authenticateSteam()
        +authenticateTokenGenerate()
    }
    
    class StorageMethods {
        +storageList()
        +storageRead()
        +storageWrite()
        +storageDelete()
        +storageIndexList()
        +multiUpdate()
    }
    
    class MatchMethods {
        +matchCreate()
        +matchGet()
        +matchList()
        +matchSignal()
    }
    
    class MetricsMethods {
        +metricsCounterAdd()
        +metricsGaugeSet()
        +metricsTimerRecord()
    }
    
    class SatoriMethods {
        +getSatori()
        +authenticate()
        +eventsPublish()
        +flagsList()
        +flagsGet()
        +flagsUpdate()
        +propertiesGet()
        +propertiesUpdate()
    }
    
    class PartyMethods {
        +partyList()
    }
    
    NakamaModule --> AuthenticateMethods
    NakamaModule --> StorageMethods
    NakamaModule --> MatchMethods
    NakamaModule --> MetricsMethods
    NakamaModule --> SatoriMethods
    NakamaModule --> PartyMethods
```

Sources:  
- [server/runtime_lua_nakama.go:134-326]()  
- [server/runtime_javascript_nakama.go:145-313]()  
- [server/runtime_go_nakama.go:97-399]()  
- [internal/satori/satori.go:212-369]()

## Runtime Execution Modes

Nakama executes runtime code in different modes depending on context:

| Mode                        | Description                             |
|-----------------------------|--------------------------------------|
| `RuntimeExecutionModeRPC`    | RPC function execution                |
| `RuntimeExecutionModeBefore` | Before-hooks for API or realtime       |
| `RuntimeExecutionModeAfter`  | After-hooks for API or realtime        |
| `RuntimeExecutionModeMatchmaker` | Matchmaker matched callback         |
| `RuntimeExecutionModeTournamentEnd` | Tournament end callback             |
| `RuntimeExecutionModeTournamentReset` | Tournament reset callback           |
| `RuntimeExecutionModeLeaderboardReset` | Leaderboard reset callback          |
| `RuntimeExecutionModeMatch`  | Authoritative match handler execution |
| `RuntimeExecutionModeRunOnce`| One-time initialization code          |
| `RuntimeExecutionModeShutdown`| Server shutdown callback              |
| `RuntimeExecutionModeStorageIndexFilter` | Storage index filtering            |
| `RuntimeExecutionModeMatchmakerOverride` | Matchmaker override callback       |
| `RuntimeExecutionModeIAPNotification` | In-App Purchase notification handler|
| `RuntimeExecutionModeSubscriptionNotification` | Subscription notification handler  |

```mermaid
flowchart TD
    subgraph "Request Lifecycle"
        Client["Client Request"] --> BeforeHook["Before Hook"]
        BeforeHook --> CoreLogic["Core Logic"]
        CoreLogic --> AfterHook["After Hook"]
        AfterHook --> Response["Response to Client"]
    end
    
    subgraph "Event-Based Execution"
        Events["Server Events"] --> EventHandlers["Event Handlers"]
        EventHandlers --> CustomLogic["Custom Logic"]
    end
    
    subgraph "Execution Modes"
        RPC["RPC Mode"]
        Before["Before Mode"]
        After["After Mode"]
        Matchmaker["Matchmaker Mode"]
        Tournament["Tournament End/Reset Mode"]
        Leaderboard["Leaderboard Reset Mode"]
        Match["Match Mode"]
        RunOnce["RunOnce Mode"]
        Shutdown["Shutdown Mode"]
        StorageFilter["Storage Index Filter Mode"]
        MatchmakerOverride["Matchmaker Override Mode"]
        IAP["IAP Notification Mode"]
        Subscription["Subscription Notification Mode"]
    end
    
    BeforeHook --> Before
    AfterHook --> After
    Client --> RPC
    Events --> Matchmaker
    Events --> Tournament
    Events --> Leaderboard
    Events --> Match
    Events --> Shutdown
    Events --> StorageFilter
    Events --> MatchmakerOverride
    Events --> IAP
    Events --> Subscription
```

Sources:  
- [server/runtime.go:51-76]()  
- [server/runtime_lua.go:601-627]()

## Local Caching

The runtime system provides an in-memory local cache which can be used by your custom code to store frequently accessed data during runtime execution. This cache is scoped per runtime instance and accessed via functions like `localcacheGet`, `localcachePut`, `localcacheDelete`, and `localcacheClear`.

```mermaid
flowchart LR
    RuntimeCode["Runtime Code"] -->|localcachePut| Cache["Local Cache"]
    RuntimeCode -->|localcacheGet| Cache
    RuntimeCode -->|localcacheDelete| Cache
    RuntimeCode -->|localcacheClear| Cache
```

This cache helps reduce overhead from repeatedly fetching data from databases or external services during runtime executions.

```mermaid
sequenceDiagram
    participant Code as "Runtime Code"
    participant Cache as "Local Cache"
    participant DB as "Database"
    
    Code->>Cache: localcacheGet("config")
    alt Cache Hit
        Cache-->>Code: Return cached value
    else Cache Miss
        Code->>DB: Query database
        DB-->>Code: Return data
        Code->>Cache: localcachePut("config", data, ttl)
    end
    
    Note over Code,Cache: Later execution...
    
    Code->>Cache: localcacheGet("config")
    Cache-->>Code: Return cached value
```

Sources:  
- [server/runtime_lua_nakama.go:758-798]()  
- [server/runtime_javascript_nakama.go:301-304]()

## Runtime Lifecycle

The runtime starts by loading enabled modules. For each module, its code is parsed and executed to register callbacks. During operation, Nakama maintains a pool of runtime instances. When a request triggering runtime code arrives, Nakama fetches an available runtime instance from the pool, executes the registered function, then returns the instance to the pool for reuse. This reuse minimizes performance overhead.

On server shutdown, registered shutdown callbacks execute to allow cleanup.

```mermaid
flowchart TD
    Start["Server Startup"] --> LoadModules["Load Runtime Modules"]
    LoadModules --> Initialize["Initialize Modules"]
    Initialize --> RegisterCallbacks["Register Callbacks"]
    RegisterCallbacks --> WaitRequests["Wait for Requests"]
    
    WaitRequests --> ExecuteCode["Execute Custom Code"]
    ExecuteCode --> CacheResult["Cache Results (Optional)"]
    ExecuteCode --> ReturnToPool["Return Runtime to Pool"]
    
    WaitRequests --> Shutdown["Server Shutdown"]
    Shutdown --> ExecuteShutdown["Execute Shutdown Callbacks"]
    ExecuteShutdown --> End["End"]
```

Sources:  
- [server/runtime_lua.go:108-111]()  
- [server/runtime_javascript.go:170-173]()

---

This page serves as the high-level entry point to understanding Nakama’s runtime environment, its languages, execution flow, and APIs. For detailed information, usage, and API references, see the child pages:

- See [Lua Runtime](#3.1) for Lua scripting integration, API, and context details.  
- See [JavaScript Runtime](#3.2) for JavaScript/TypeScript runtime usage, VM management, and modules.  
- See [Go Runtime](#3.3) for Go plugin development, native integration, and usage patterns.  
- See [Runtime Hooks](#3.4) for the before/after hook system for API requests, RPC functions, and event handlers.

The runtime system is a powerful extensibility tool, enabling complex game backend logic to run directly within Nakama’s distributed server infrastructure.

Sources Summary:  
- [server/runtime.go:39-48]()  
- [server/runtime_lua_nakama.go:62-132]()  
- [server/runtime_lua.go:89-114,117-123,331-534,758-798]()  
- [server/runtime_javascript_nakama.go:59-143]()  
- [server/runtime_javascript.go:46-62,151-176,170-173]()  
- [server/runtime_javascript_init.go:29-31,102-179,104-110]()  
- [server/runtime_go_nakama.go:42-95]()  
- [server/runtime_go.go:42-81,106-112]()  
- [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:37-43,102-160]()  
- [internal/satori/satori.go:40-62,212-369]()

---

