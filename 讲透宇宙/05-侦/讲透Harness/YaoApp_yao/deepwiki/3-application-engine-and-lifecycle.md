<!-- source: DeepWiki mcp.deepwiki.com · repo YaoApp/yao · page 3 Application Engine and Lifecycle · fetched 2026-11-13 -->

# Application Engine and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/dump.go](cmd/dump.go)
- [cmd/inspect.go](cmd/inspect.go)
- [cmd/migrate.go](cmd/migrate.go)
- [cmd/pack.go](cmd/pack.go)
- [cmd/restore.go](cmd/restore.go)
- [cmd/root.go](cmd/root.go)
- [cmd/run.go](cmd/run.go)
- [cmd/start.go](cmd/start.go)
- [cmd/version.go](cmd/version.go)
- [config/config.go](config/config.go)
- [engine/load.go](engine/load.go)
- [engine/load_test.go](engine/load_test.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [main.go](main.go)
- [pack/pack.go](pack/pack.go)
- [share/api_test.go](share/api_test.go)
- [share/const.go](share/const.go)
- [share/session.go](share/session.go)

</details>



This document covers the core application engine, its initialization sequence, component loading lifecycle, and configuration management system. The engine orchestrates the loading of all Yao subsystems in a specific order to ensure proper dependency resolution.

For information about individual subsystems loaded by the engine, see the SUI Framework ([4](#4)), AI Agent Framework ([5](#5)), and other component-specific pages. For details on startup configuration and environment variables, see [3.1](#3.1). For command-line interface usage, see [3.2](#3.2).

---

## Engine Architecture Overview

The application engine follows a three-tier initialization pattern: entry point → command execution → engine loading.

```mermaid
graph TB
    subgraph "Entry Point"
        Main["main.go<br/>main()"]
    end
    
    subgraph "Command Layer"
        CmdExecute["cmd.Execute()"]
        RootCmd["rootCmd"]
        StartCmd["startCmd"]
        RunCmd["runCmd"]
        MigrateCmd["migrateCmd"]
        Boot["Boot()"]
    end
    
    subgraph "Configuration Layer"
        ConfInit["config.Init()"]
        LoadFrom["config.LoadFrom()"]
        EnvFile[".env file"]
        AppYao["app.yao/app.json"]
        ConfStruct["config.Conf"]
    end
    
    subgraph "Engine Layer"
        EngineLoad["engine.Load()"]
        LoadOption["LoadOption"]
        LoadHooks["LoadHooks map"]
    end
    
    subgraph "Component Loading"
        DB["Database Connection"]
        Runtime["V8 Runtime"]
        Scripts["Scripts"]
        Models["Models"]
        SUI["SUI System"]
        Agents["Agents"]
    end
    
    Main --> CmdExecute
    CmdExecute --> RootCmd
    RootCmd --> StartCmd
    RootCmd --> RunCmd
    RootCmd --> MigrateCmd
    
    StartCmd --> Boot
    RunCmd --> Boot
    Boot --> LoadFrom
    LoadFrom --> EnvFile
    LoadFrom --> ConfStruct
    
    StartCmd --> EngineLoad
    RunCmd --> EngineLoad
    EngineLoad --> LoadOption
    
    EngineLoad --> DB
    EngineLoad --> Runtime
    EngineLoad --> Scripts
    EngineLoad --> Models
    EngineLoad --> SUI
    EngineLoad --> Agents
    
    ConfStruct --> EngineLoad
    
    EngineLoad --> LoadHooks
```

**Diagram: Application Entry and Engine Initialization Flow**

Sources: [main.go:1-29](), [cmd/root.go:82-185](), [cmd/start.go:38-99](), [engine/load.go:48-88]()

---

## Boot Process

The `Boot()` function initializes configuration before engine loading. It determines the application root, loads environment variables, and sets up the runtime mode.

```mermaid
graph TD
    Boot["Boot() Entry"]
    CheckAppPath{"appPath<br/>specified?"}
    UseAppPath["Use appPath"]
    UseConfRoot["Use config.Conf.Root"]
    
    LoadEnv["config.LoadFrom()<br/>.env file"]
    
    CheckBuildin{"share.BUILDIN<br/>== true?"}
    SetBinary["Set YAO_APP_SOURCE<br/>to ::binary"]
    
    CheckYazFile{"yazFile<br/>specified?"}
    SetYazFile["Set YAO_APP_SOURCE<br/>to yazFile"]
    
    CheckMode{"config.Conf.Mode<br/>value?"}
    SetProduction["config.Production()"]
    SetDevelopment["config.Development()"]
    
    CheckLicense{"licenseKey<br/>specified?"}
    SetCipher["pack.SetCipher()"]
    
    Done["Boot Complete"]
    
    Boot --> CheckAppPath
    CheckAppPath -->|Yes| UseAppPath
    CheckAppPath -->|No| UseConfRoot
    
    UseAppPath --> LoadEnv
    UseConfRoot --> LoadEnv
    
    LoadEnv --> CheckBuildin
    CheckBuildin -->|Yes| SetBinary
    CheckBuildin -->|No| CheckYazFile
    
    SetBinary --> CheckMode
    CheckYazFile -->|Yes| SetYazFile
    CheckYazFile -->|No| CheckMode
    SetYazFile --> CheckMode
    
    CheckMode -->|production| SetProduction
    CheckMode -->|development| SetDevelopment
    CheckMode -->|other| CheckLicense
    
    SetProduction --> CheckLicense
    SetDevelopment --> CheckLicense
    
    CheckLicense -->|Yes| SetCipher
    CheckLicense -->|No| Done
    SetCipher --> Done
```

**Diagram: Boot() Function Decision Flow**

The boot process handles three application source modes:
- **Disk mode**: Loads from filesystem directory (`config.Conf.Root`)
- **Binary mode**: Loads from embedded binary data (`share.BUILDIN = true`)
- **YAZ mode**: Loads from packaged `.yaz` file

Sources: [cmd/root.go:188-221](), [config/config.go:29-54](), [config/config.go:96-187]()

---

## Configuration System

Configuration is loaded from `.env` files and merged with environment variables. The system automatically detects the application root by searching for `app.yao`, `app.json`, or `app.jsonc` files.

| Configuration Field | Environment Variable | Default Value | Description |
|---------------------|---------------------|---------------|-------------|
| `Root` | `YAO_ROOT` | Current directory | Application root path |
| `AppSource` | `YAO_APP_SOURCE` | Same as Root | Source location (dir/binary/yaz) |
| `Mode` | `YAO_MODE` | `production` | Runtime mode |
| `Port` | `YAO_PORT` | `5099` | HTTP server port |
| `Host` | `YAO_HOST` | `127.0.0.1` | HTTP server host |
| `Log` | `YAO_LOG` | `logs/application.log` | Log file path |
| `Session.Store` | `YAO_SESSION_STORE` | `file` | Session storage (file/redis) |
| `DB.Driver` | `YAO_DB_DRIVER` | `sqlite3` | Database driver |
| `Runtime.Mode` | `YAO_RUNTIME_MODE` | `standard` | V8 runtime mode |

**Table: Core Configuration Fields**

The configuration loading sequence:

1. **Auto-detect root**: `findAppRoot()` traverses up from current directory to find `app.yao` ([config/config.go:67-93]())
2. **Load .env file**: `godotenv.Overload()` reads environment variables ([config/config.go:110]())
3. **Parse environment**: `env.Parse()` populates `Config` struct ([config/config.go:125-127]())
4. **Apply defaults**: Missing values filled with defaults ([config/config.go:130-186]())
5. **Set mode-specific settings**: Adjust logging and runtime based on mode ([config/config.go:203-227]())

Sources: [config/config.go:1-288](), [cmd/root.go:188-221]()

---

## Component Loading Sequence

The `engine.Load()` function loads components in a strict dependency order. Each component is loaded via `loadStep()` which wraps the loading function with timing and progress reporting.

```mermaid
graph TD
    Start["engine.Load() Entry"]
    
    Step01["1. Load Application<br/>loadApp()"]
    Step02["2. Database<br/>share.DBConnect()"]
    Step03["3. Certificates<br/>cert.Load()"]
    Step04["4. Connectors<br/>connector.Load()"]
    Step05["5. FileSystem<br/>fs.Load()"]
    Step06["6. i18n<br/>i18n.Load()"]
    Step07["7. V8 Runtime<br/>runtime.Start()"]
    Step08["8. Query Engine<br/>query.Load()"]
    Step09["9. Scripts<br/>script.Load()"]
    Step10["10. Models<br/>model.Load()"]
    Step11["11. Flows<br/>flow.Load()"]
    Step12["12. Stores<br/>store.Load()"]
    Step13["13. Uploaders<br/>attachment.Load()"]
    Step14["14. Messengers<br/>messenger.Load()"]
    Step15["15. Plugins<br/>plugin.Load()"]
    Step16["16. Widgets<br/>widgets.Load()"]
    Step17["17. APIs<br/>api.Load()"]
    Step18["18. Sockets<br/>socket.Load()"]
    Step19["19. WebSockets<br/>websocket.Load()"]
    Step20["20. Tasks<br/>task.Load()"]
    Step21["21. Schedules<br/>schedule.Load()"]
    Step22["22. AIGC<br/>aigc.Load()"]
    Step23["23. Custom Widgets<br/>widget.Load()"]
    Step24["24. Widget Instances<br/>widget.LoadInstances()"]
    Step25["25. SUI<br/>sui.Load()"]
    Step26["26. Moapi<br/>moapi.Load()"]
    Step27["27. Pipe<br/>pipe.Load()"]
    Step28["28. MCP<br/>mcp.Load()"]
    Step29["29. Knowledge Base<br/>kb.Load()"]
    Step30["30. Agents<br/>agent.Load()"]
    
    CustomHooks["Custom LoadHooks"]
    
    Step31["31. OpenAPI<br/>openapi.Load()"]
    Step32["AfterLoad Hook<br/>process.Of()"]
    
    Done["Return warnings, err"]
    
    Start --> Step01
    Step01 --> Step02
    Step02 --> Step03
    Step03 --> Step04
    Step04 --> Step05
    Step05 --> Step06
    Step06 --> Step07
    Step07 --> Step08
    Step08 --> Step09
    Step09 --> Step10
    Step10 --> Step11
    Step11 --> Step12
    Step12 --> Step13
    Step13 --> Step14
    Step14 --> Step15
    Step15 --> Step16
    Step16 --> Step17
    Step17 --> Step18
    Step18 --> Step19
    Step19 --> Step20
    Step20 --> Step21
    Step21 --> Step22
    Step22 --> Step23
    Step23 --> Step24
    Step24 --> Step25
    Step25 --> Step26
    Step26 --> Step27
    Step27 --> Step28
    Step28 --> Step29
    Step29 --> Step30
    Step30 --> CustomHooks
    CustomHooks --> Step31
    Step31 --> Step32
    Step32 --> Done
```

**Diagram: Sequential Component Loading Order**

Each `loadStep()` call measures execution time and invokes an optional progress callback:

```
loadStep(name, loadFunc, callback) -> error
```

The progress callback receives the component name and duration string, enabling development-mode progress display. All errors are collected as warnings rather than halting the entire load process.

Sources: [engine/load.go:74-392]()

---

## Load Options and Hooks

The `LoadOption` structure controls engine behavior during different lifecycle phases:

```go
type LoadOption struct {
    Action           string  // "start", "run", "migrate", "dump", "restore"
    IgnoredAfterLoad bool    // Skip AfterLoad process hook
    IsReload         bool    // Indicates this is a reload operation
}
```

**Custom Load Hooks**: Extensions can register custom loading steps via `RegisterLoadHook()`:

```go
engine.RegisterLoadHook("custom-widget", func(cfg config.Config) error {
    // Custom initialization logic
    return nil
})
```

Registered hooks execute after built-in components but before OpenAPI ([engine/load.go:48-58](), [engine/load.go:358-364]()).

**AfterLoad Hook**: Applications can define a process to run after all components load by setting `share.App.AfterLoad` in `app.yao`:

```json
{
  "name": "My App",
  "afterLoad": "scripts.bootstrap.AfterLoad",
  "afterMigrate": "scripts.bootstrap.AfterMigrate"
}
```

Sources: [engine/load.go:48-67](), [engine/load.go:376-390](), [share/const.go:1-35]()

---

## Application Loading (loadApp)

The `loadApp()` function handles three distinct application source modes:

```mermaid
graph TD
    LoadApp["loadApp() Entry"]
    
    CheckBuildin{"share.BUILDIN<br/>== true?"}
    
    subgraph "Binary Mode"
        GetExec["Get Executable Path<br/>os.Executable()"]
        TryCache["Try application.OpenFromYazCache()"]
        CacheOK{"Cache<br/>Valid?"}
        ReadBin["data.ReadApp()<br/>Read Embedded Data"]
        OpenBin["application.OpenFromYaz()"]
    end
    
    CheckYaz{"Root ends with<br/>.yaz?"}
    
    subgraph "YAZ Mode"
        OpenYaz["application.OpenFromYazFile()"]
    end
    
    subgraph "Disk Mode"
        OpenDisk["application.OpenFromDisk()"]
    end
    
    LoadIntoApp["application.Load(app)"]
    
    CheckAppFile{"Which file<br/>exists?"}
    ReadAppYao["Read app.yao"]
    ReadAppJsonc["Read app.jsonc"]
    ReadAppJson["Read app.json"]
    
    ReplaceEnv["Replace $ENV.* with<br/>os.Getenv()"]
    ParseApp["application.Parse()<br/>→ share.App"]
    
    SetPrefix{"share.App.Prefix<br/>empty?"}
    DefaultPrefix["Set to 'yao_'"]
    
    Done["Return nil"]
    
    LoadApp --> CheckBuildin
    
    CheckBuildin -->|Yes| GetExec
    GetExec --> TryCache
    TryCache --> CacheOK
    CacheOK -->|Yes| LoadIntoApp
    CacheOK -->|No| ReadBin
    ReadBin --> OpenBin
    OpenBin --> LoadIntoApp
    
    CheckBuildin -->|No| CheckYaz
    CheckYaz -->|Yes| OpenYaz
    CheckYaz -->|No| OpenDisk
    
    OpenYaz --> LoadIntoApp
    OpenDisk --> LoadIntoApp
    
    LoadIntoApp --> CheckAppFile
    CheckAppFile -->|app.yao| ReadAppYao
    CheckAppFile -->|app.jsonc| ReadAppJsonc
    CheckAppFile -->|app.json| ReadAppJson
    
    ReadAppYao --> ReplaceEnv
    ReadAppJsonc --> ReplaceEnv
    ReadAppJson --> ReplaceEnv
    
    ReplaceEnv --> ParseApp
    ParseApp --> SetPrefix
    SetPrefix -->|Yes| DefaultPrefix
    SetPrefix -->|No| Done
    DefaultPrefix --> Done
```

**Diagram: Application Source Loading Decision Tree**

The function uses a regex pattern `$ENV\.([0-9a-zA-Z_-]+)` to replace environment variable references in `app.yao` before parsing ([engine/load.go:50](), [engine/load.go:714-721]()).

Sources: [engine/load.go:636-735]()

---

## Lifecycle States and Operations

The engine supports multiple lifecycle operations beyond initial loading:

### Reload

The `Reload()` function re-initializes most components without shutting down the database or runtime. It skips database connection and runtime startup since those remain active:

```mermaid
graph LR
    Reload["engine.Reload()"]
    LoadApp["loadApp()"]
    ReloadCerts["cert.Load()"]
    ReloadFS["fs.Load()"]
    ReloadScripts["script.Load()"]
    ReloadModels["model.Load()"]
    ReloadOther["...other components..."]
    AfterLoad["AfterLoad Hook"]
    
    Reload --> LoadApp
    LoadApp --> ReloadCerts
    ReloadCerts --> ReloadFS
    ReloadFS --> ReloadScripts
    ReloadScripts --> ReloadModels
    ReloadModels --> ReloadOther
    ReloadOther --> AfterLoad
```

**Diagram: Reload Operation (Partial Re-initialization)**

Sources: [engine/load.go:434-612]()

### Unload

The `Unload()` function performs graceful shutdown:

```mermaid
graph TD
    Unload["engine.Unload()"]
    StopRuntime["runtime.Stop()<br/>Terminate V8 isolates"]
    CloseDB["share.DBClose()<br/>Close DB connections"]
    UnloadQuery["query.Unload()<br/>Close query engine"]
    UnloadConn["connector.Unload()<br/>Close connectors"]
    Done["Return error"]
    
    Unload --> StopRuntime
    StopRuntime --> CloseDB
    CloseDB --> UnloadQuery
    UnloadQuery --> UnloadConn
    UnloadConn --> Done
```

**Diagram: Unload Operation (Graceful Shutdown)**

Sources: [engine/load.go:396-431]()

### Restart

The `Restart()` function combines unload and load operations:

```go
engine.Restart(cfg, options) 
    = engine.Unload() + engine.Load(cfg, options)
```

Sources: [engine/load.go:615-633]()

---

## Service Lifecycle Integration

After engine loading completes, the `start` command initializes runtime services:

```mermaid
graph TD
    LoadComplete["Engine Load Complete"]
    
    StartTasks["itask.Start()<br/>Start Background Tasks"]
    StartSchedules["ischedule.Start()<br/>Start Cron Jobs"]
    StartHTTP["service.Start()<br/>HTTP Server"]
    
    DevMode{"Development<br/>Mode?"}
    StartWatch["service.Watch()<br/>File Watcher"]
    
    EventLoop["Event Loop"]
    
    subgraph "Event Types"
        EventReady["http.READY"]
        EventClosed["http.CLOSED"]
        EventError["http.ERROR"]
        EventInterrupt["os.Interrupt"]
    end
    
    Shutdown["Shutdown Sequence"]
    StopTasks["itask.Stop()"]
    StopSchedules["ischedule.Stop()"]
    StopService["service.Stop()"]
    StopSession["share.SessionStop()"]
    KillPlugins["plugin.KillAll()"]
    
    LoadComplete --> StartTasks
    StartTasks --> StartSchedules
    StartSchedules --> StartHTTP
    StartHTTP --> DevMode
    
    DevMode -->|Yes| StartWatch
    DevMode -->|No| EventLoop
    StartWatch --> EventLoop
    
    EventLoop --> EventReady
    EventLoop --> EventClosed
    EventLoop --> EventError
    EventLoop --> EventInterrupt
    
    EventClosed --> Shutdown
    EventError --> Shutdown
    EventInterrupt --> Shutdown
    
    Shutdown --> StopTasks
    StopTasks --> StopSchedules
    StopSchedules --> StopService
    StopService --> StopSession
    StopSession --> KillPlugins
```

**Diagram: Post-Load Service Startup and Event Loop**

The development-mode file watcher monitors for changes and triggers automatic reloads ([cmd/start.go:241-247]()).

Sources: [cmd/start.go:221-298](), [share/session.go:1-78]()

---

## Runtime Modes

The engine supports two primary runtime modes configured via `YAO_MODE`:

### Production Mode

```go
config.Production()
```

- Sets `log.SetLevel(log.InfoLevel)`
- Uses `gin.ReleaseMode`
- Disables `migrate` command unless `--force` flag provided
- Optimizes V8 runtime for performance

### Development Mode

```go
config.Development()
```

- Sets `log.SetLevel(log.TraceLevel)`
- Uses `gin.DebugMode`
- Enables file watching with auto-reload
- Shows detailed loading progress with timing
- Prints API lists, task lists, and connector information on startup

Mode switching affects logging, error handling, and available CLI commands ([config/config.go:203-227]()).

Sources: [config/config.go:203-227](), [cmd/start.go:78-106](), [cmd/migrate.go:34-37]()

---

## Error Handling and Warnings

The loading system collects non-fatal errors as warnings rather than failing immediately:

```go
type Warning struct {
    Widget string  // Component name (e.g., "Model", "Script", "SUI")
    Error  error   // The error that occurred
}
```

Each `loadStep()` that fails appends a `Warning` to the returned slice. This allows the engine to start even if some components have issues, while still reporting problems to the operator ([engine/load.go:68-72](), [engine/load.go:88-392]()).

Fatal errors that prevent startup (database connection, runtime initialization) return immediately and halt the loading process.

Sources: [engine/load.go:68-85](), [cmd/start.go:93-106](), [cmd/start.go:260-268]()

---

## Session Management

Session storage initializes before engine loading via `share.SessionStart()`:

```mermaid
graph TD
    SessionStart["share.SessionStart()"]
    
    CheckStore{"config.Conf.Session.Store"}
    
    subgraph "File Mode"
        GetFilePath["Default: data/.session.db"]
        OpenBunt["session.NewBuntDB(file)"]
        RegisterFile["session.Register('file', burndb)"]
    end
    
    subgraph "Redis Mode"
        SetDefaults["Port: 6379<br/>DB: 1"]
        ConnectRedis["session.NewRedis(host, args)"]
        RegisterRedis["session.Register('redis', rdb)"]
    end
    
    SetName["session.Name = store"]
    Done["Return error"]
    
    SessionStart --> CheckStore
    CheckStore -->|file| GetFilePath
    CheckStore -->|redis| SetDefaults
    
    GetFilePath --> OpenBunt
    OpenBunt --> RegisterFile
    RegisterFile --> SetName
    
    SetDefaults --> ConnectRedis
    ConnectRedis --> RegisterRedis
    RegisterRedis --> SetName
    
    SetName --> Done
```

**Diagram: Session Storage Initialization**

The session system must initialize before HTTP server startup. File-based sessions use BuntDB, while production deployments typically use Redis for distributed session support.

Sources: [share/session.go:1-78](), [cmd/start.go:44]()

---

## Command Integration

Different CLI commands use the engine with different load options:

| Command | Action | IgnoredAfterLoad | Purpose |
|---------|--------|------------------|---------|
| `start` | `"start"` | `false` | Full application startup |
| `run` | `"run"` | `false` | Execute single process |
| `migrate` | `"migrate"` | `false` | Update database schema |
| `dump` | `"dump"` | N/A | Export application data |
| `restore` | `"restore"` | N/A | Import application data |

Each command calls `Boot()` before `engine.Load()` to ensure configuration is initialized ([cmd/start.go:51-55](), [cmd/run.go:55-72](), [cmd/migrate.go:32-40]()).

Sources: [cmd/start.go:38-99](), [cmd/run.go:26-83](), [cmd/migrate.go:20-44]()

---

## Extension Points

The engine provides multiple extension mechanisms:

1. **Custom LoadHooks**: Register via `engine.RegisterLoadHook()` ([engine/load.go:52-58]())
2. **AfterLoad Process**: Define in `app.yao` as `"afterLoad": "process.name"` ([engine/load.go:376-390]())
3. **AfterMigrate Process**: Define in `app.yao` as `"afterMigrate": "process.name"` ([cmd/migrate.go:99-111]())
4. **Component-specific hooks**: Individual subsystems may provide their own initialization hooks

These extension points allow applications to customize initialization without modifying core engine code.

Sources: [engine/load.go:48-67](), [engine/load.go:376-390](), [cmd/migrate.go:99-111]()

---

