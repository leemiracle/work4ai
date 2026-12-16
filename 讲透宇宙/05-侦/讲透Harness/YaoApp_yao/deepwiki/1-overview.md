<!-- source: DeepWiki mcp.deepwiki.com · repo YaoApp/yao · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/assistant/agent.go](agent/assistant/agent.go)
- [agent/assistant/load.go](agent/assistant/load.go)
- [agent/assistant/search.go](agent/assistant/search.go)
- [agent/assistant/types.go](agent/assistant/types.go)
- [agent/context/chat.go](agent/context/chat.go)
- [agent/context/message.go](agent/context/message.go)
- [agent/context/types.go](agent/context/types.go)
- [agent/i18n/builtin.go](agent/i18n/builtin.go)
- [agent/load.go](agent/load.go)
- [agent/load_test.go](agent/load_test.go)
- [agent/types/types.go](agent/types/types.go)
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
- [data/bindata.go](data/bindata.go)
- [engine/load.go](engine/load.go)
- [engine/load_test.go](engine/load_test.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [main.go](main.go)
- [pack/pack.go](pack/pack.go)
- [share/api_test.go](share/api_test.go)
- [sui/api/render.go](sui/api/render.go)
- [sui/core/build.go](sui/core/build.go)
- [sui/core/compile.go](sui/core/compile.go)
- [sui/core/context.go](sui/core/context.go)
- [sui/core/data.go](sui/core/data.go)
- [sui/core/event.go](sui/core/event.go)
- [sui/core/injections.go](sui/core/injections.go)
- [sui/core/jit.go](sui/core/jit.go)
- [sui/core/parser.go](sui/core/parser.go)
- [sui/core/script.go](sui/core/script.go)
- [sui/core/token.go](sui/core/token.go)
- [sui/core/token_test.go](sui/core/token_test.go)
- [sui/core/translate.go](sui/core/translate.go)
- [sui/core/types.go](sui/core/types.go)
- [sui/core/utils.go](sui/core/utils.go)
- [sui/libsui/index.ts](sui/libsui/index.ts)
- [sui/libsui/utils.ts](sui/libsui/utils.ts)
- [sui/storages/local/build.go](sui/storages/local/build.go)
- [yao/assistants/keyword/prompts.yml](yao/assistants/keyword/prompts.yml)
- [yao/assistants/keyword/src/index.ts](yao/assistants/keyword/src/index.ts)
- [yao/assistants/needsearch/prompts.yml](yao/assistants/needsearch/prompts.yml)
- [yao/assistants/needsearch/src/index.ts](yao/assistants/needsearch/src/index.ts)

</details>



Yao is a comprehensive application framework written in Go that enables developers to build web applications with server-side rendered user interfaces (SUI), AI-powered agents, and team collaboration features. The framework provides a complete stack from database connectivity to frontend rendering, with a unique focus on integrating AI agents as first-class team members alongside human users.

This document provides an overview of Yao's architecture, major subsystems, and application lifecycle. For detailed information about specific subsystems:
- For SUI web interface building, see [SUI Framework](#4)
- For AI agent capabilities, see [AI Agent Framework](#5)
- For authentication and team management, see [User and Team Management](#6)
- For deployment and CI/CD, see [Development and Build System](#7)

## System Architecture

Yao is organized into three major subsystems with distinct responsibilities:

### Major Subsystems

```mermaid
graph TB
    subgraph "1. SUI - Web Interface System"
        SUI["SUI Core<br/>sui/core/build.go<br/>sui/core/parser.go"]
        SUIApi["SUI API<br/>sui/api/*"]
        Templates["Templates & Pages<br/>sui/storages/local/*"]
        Compiler["Asset Compiler<br/>esbuild integration"]
    end
    
    subgraph "2. AI Agent Framework"
        Assistant["Assistant System<br/>agent/assistant/agent.go"]
        Robot["Robot Agent<br/>agent/robot/*"]
        AgentCtx["Agent Context<br/>agent/context/types.go"]
        Search["Auto Search<br/>agent/assistant/search.go"]
    end
    
    subgraph "3. User & Team Management"
        UserAPI["User API<br/>openapi/user/login.go"]
        TeamAPI["Team Management<br/>openapi/user/team.go"]
        OAuth["OAuth Integration<br/>openapi/oauth/*"]
        Member["Member System<br/>openapi/user/member.go"]
    end
    
    subgraph "Core Engine"
        Main["main.go"]
        EngineLoad["engine/load.go<br/>Load()"]
        Config["config/config.go<br/>Conf"]
        CmdStart["cmd/start.go<br/>startCmd"]
    end
    
    subgraph "Infrastructure"
        DB["Database<br/>share.DBConnect()"]
        Runtime["V8 Runtime<br/>runtime.Start()"]
        Process["Process System<br/>process.*"]
    end
    
    Main --> CmdStart
    CmdStart --> EngineLoad
    EngineLoad --> Config
    EngineLoad --> DB
    EngineLoad --> Runtime
    EngineLoad --> SUI
    EngineLoad --> Assistant
    EngineLoad --> UserAPI
    
    SUI --> Templates
    SUI --> Compiler
    SUI --> SUIApi
    
    Assistant --> AgentCtx
    Assistant --> Search
    Assistant --> Robot
    
    UserAPI --> TeamAPI
    UserAPI --> OAuth
    TeamAPI --> Member
    
    Runtime --> Process
```

**Sources:** [engine/load.go:88-485](), [cmd/start.go:38-343](), [main.go:1-29](), [sui/core/build.go:1-600](), [agent/assistant/agent.go:1-534](), [openapi/user/login.go:1-380]()

## Application Entry Points and Lifecycle

### Command-Line Interface

Yao provides several CLI commands managed by Cobra:

| Command | File | Purpose |
|---------|------|---------|
| `yao start` | [cmd/start.go:38-300]() | Start HTTP server and application engine |
| `yao run <process>` | [cmd/run.go:1-150]() | Execute a process with arguments |
| `yao migrate` | [cmd/migrate.go]() | Update database schema |
| `yao version` | [cmd/version.go]() | Display version information |
| `yao sui` | [cmd/sui.go]() | SUI template engine commands |
| `yao agent` | [cmd/agent.go]() | Agent testing and management |

**Sources:** [cmd/root.go:1-193](), [cmd/start.go:38-300](), [cmd/run.go:1-150]()

### Startup Sequence

The application follows a carefully orchestrated 14-step loading sequence:

```mermaid
graph TD
    Start["yao start<br/>cmd/start.go:42"] --> Boot["Boot()<br/>Load .env config"]
    Boot --> CheckEmpty{"Empty Directory?"}
    
    CheckEmpty -->|Yes| Install["install()<br/>Setup init app<br/>cmd/start.go:302"]
    CheckEmpty -->|No| EngineLoad
    
    Install --> EngineLoad["engine.Load()<br/>engine/load.go:88"]
    
    EngineLoad --> Step1["1. DB Connection<br/>share.DBConnect()"]
    Step1 --> Step2["2. Certificates<br/>cert.Load()"]
    Step2 --> Step3["3. Connectors<br/>connector.Load()"]
    Step3 --> Step4["4. FileSystem<br/>fs.Load()"]
    Step4 --> Step5["5. V8 Runtime<br/>runtime.Start()"]
    Step5 --> Step6["6. Scripts<br/>script.Load()"]
    Step6 --> Step7["7. Models<br/>model.Load()"]
    Step7 --> Step8["8. Flows<br/>flow.Load()"]
    Step8 --> Step9["9. Plugins<br/>plugin.Load()"]
    Step9 --> Step10["10. Widgets<br/>widgets.Load()"]
    Step10 --> Step11["11. SUI System<br/>sui.Load()"]
    Step11 --> Step12["12. AIGC/Agents<br/>aigc.Load()"]
    Step12 --> Step13["13. Knowledge Base<br/>kb.Load()"]
    Step13 --> Step14["14. Agents<br/>agent.Load()"]
    
    Step14 --> ServiceStart["service.Start()<br/>Start HTTP server"]
    ServiceStart --> Watch{"Development Mode?"}
    Watch -->|Yes| FileWatch["service.Watch()<br/>Auto-reload"]
    Watch -->|No| Ready
    FileWatch --> Ready["Server Ready<br/>Port 5099"]
    
    Ready --> Serve["Handle Requests"]
```

**Sources:** [cmd/start.go:51-299](), [engine/load.go:88-485]()

### Component Loading Order

The sequential loading ensures dependencies are satisfied:

```mermaid
graph LR
    subgraph "Phase 1: Infrastructure"
        P1DB["DB<br/>engine/load.go:117"]
        P1Cert["Cert<br/>engine/load.go:125"]
        P1Conn["Connector<br/>engine/load.go:133"]
        P1FS["FileSystem<br/>engine/load.go:141"]
    end
    
    subgraph "Phase 2: Runtime"
        P2Runtime["V8 Runtime<br/>engine/load.go:157"]
        P2Query["Query Engine<br/>engine/load.go:165"]
        P2Script["Scripts<br/>engine/load.go:173"]
    end
    
    subgraph "Phase 3: Data Layer"
        P3Model["Models<br/>engine/load.go:181"]
        P3Flow["Flows<br/>engine/load.go:189"]
        P3Store["Stores<br/>engine/load.go:197"]
    end
    
    subgraph "Phase 4: Application"
        P4Widget["Widgets<br/>engine/load.go:231"]
        P4API["APIs<br/>engine/load.go:246"]
        P4SUI["SUI<br/>engine/load.go:310"]
        P4Agent["Agents<br/>engine/load.go:334"]
    end
    
    P1DB --> P1Cert
    P1Cert --> P1Conn
    P1Conn --> P1FS
    P1FS --> P2Runtime
    
    P2Runtime --> P2Query
    P2Query --> P2Script
    P2Script --> P3Model
    
    P3Model --> P3Flow
    P3Flow --> P3Store
    P3Store --> P4Widget
    
    P4Widget --> P4API
    P4API --> P4SUI
    P4SUI --> P4Agent
```

**Sources:** [engine/load.go:88-485]()

## Configuration System

### Configuration Loading

Yao uses a hierarchical configuration system:

```mermaid
graph TD
    FindRoot["findAppRoot()<br/>config/config.go:68"]
    FindRoot --> CheckEnv{"YAO_ROOT env?"}
    
    CheckEnv -->|Yes| UseEnv["Use YAO_ROOT"]
    CheckEnv -->|No| TraverseUp["Traverse up<br/>looking for app.yao"]
    
    TraverseUp --> FoundApp{"app.yao found?"}
    FoundApp -->|Yes| SetRoot["Set root directory"]
    FoundApp -->|No| UseCurrent["Use current dir"]
    
    UseEnv --> LoadEnv
    SetRoot --> LoadEnv
    UseCurrent --> LoadEnv
    
    LoadEnv["Load .env file<br/>config/config.go:44"]
    LoadEnv --> ParseEnv["Parse environment<br/>env.Parse()"]
    ParseEnv --> ApplyMode["ApplyMode()<br/>config/config.go:57"]
    
    ApplyMode --> CheckMode{"Mode?"}
    CheckMode -->|production| Prod["Production()<br/>Gin release mode"]
    CheckMode -->|development| Dev["Development()<br/>Gin debug mode"]
```

### Configuration Structure

The `Config` struct defined in [config/config.go]() contains:

| Field | Type | Purpose |
|-------|------|---------|
| `Root` | string | Application root directory |
| `Mode` | string | "production" or "development" |
| `Host` | string | HTTP server bind address |
| `Port` | int | HTTP server port (default: 5099) |
| `DB` | DBConfig | Database connection settings |
| `Runtime` | RuntimeConfig | V8 runtime configuration |
| `Session` | SessionConfig | Session store settings |

**Sources:** [config/config.go:1-215]()

## Data Storage Architecture

### Database Connectivity

```mermaid
graph LR
    subgraph "Database Abstraction"
        DBConnect["share.DBConnect()<br/>config.DB"]
        MySQL["MySQL Driver<br/>go-sql-driver/mysql"]
        Postgres["PostgreSQL Driver<br/>lib/pq"]
        SQLite["SQLite Driver<br/>mattn/go-sqlite3"]
    end
    
    subgraph "ORM Layer"
        Model["Model System<br/>model.Load()"]
        Query["Query Engine<br/>query.Load()"]
        Xun["XUN QueryDSL<br/>yaoapp/xun"]
    end
    
    subgraph "Application Access"
        Process["Process API<br/>models.*"]
        Flow["Flow Engine<br/>flows/*"]
        Widget["Widgets<br/>table/form/chart"]
    end
    
    DBConnect --> MySQL
    DBConnect --> Postgres
    DBConnect --> SQLite
    
    Model --> Xun
    Query --> Xun
    Xun --> DBConnect
    
    Process --> Model
    Flow --> Query
    Widget --> Model
```

**Sources:** [engine/load.go:117-122](), [go.mod:38]()

### Store System

Yao provides key-value storage for caching and session management:

```mermaid
graph TB
    subgraph "Store Types"
        Redis["Redis Store<br/>go-redis/redis"]
        LRU["LRU Cache<br/>In-memory"]
        Xun["XUN Store<br/>Database-backed"]
    end
    
    subgraph "Usage"
        Session["Session Storage<br/>config.Session"]
        Cache["Application Cache<br/>store.Get()"]
        SUICache["SUI Page Cache<br/>DSL.CacheStore"]
        AgentMemory["Agent Memory<br/>agent/memory/*"]
    end
    
    Redis --> Session
    Redis --> Cache
    LRU --> SUICache
    Xun --> AgentMemory
```

**Sources:** [engine/load.go:197-202](), [go.mod:78](), [go.mod:122]()

## Process System

The process system is Yao's mechanism for invoking backend logic and cross-component communication:

### Process Registration

```mermaid
graph TD
    subgraph "Process Registration Points"
        Models["Models<br/>model.Load()<br/>Register: models.*"]
        Flows["Flows<br/>flow.Load()<br/>Register: flows.*"]
        Scripts["Scripts<br/>script.Load()<br/>Register: scripts.*"]
        Plugins["Plugins<br/>plugin.Load()<br/>Register: plugins.*"]
        Widgets["Widgets<br/>widgets.Load()<br/>Register: widgets.*"]
    end
    
    subgraph "Process Registry"
        ProcessMap["process.Processes<br/>map[string]Process"]
    end
    
    subgraph "Invocation"
        HTTP["HTTP API<br/>/api/__yao/process/:name"]
        Internal["Internal Call<br/>process.New().Exec()"]
        Script["Script Call<br/>Process()"]
    end
    
    Models --> ProcessMap
    Flows --> ProcessMap
    Scripts --> ProcessMap
    Plugins --> ProcessMap
    Widgets --> ProcessMap
    
    ProcessMap --> HTTP
    ProcessMap --> Internal
    ProcessMap --> Script
```

### Built-in Process Namespaces

| Namespace | Provider | Example |
|-----------|----------|---------|
| `models.*` | Model definitions | `models.user.Find` |
| `flows.*` | Flow definitions | `flows.auth.Login` |
| `scripts.*` | TypeScript/JavaScript | `scripts.lib.Utils` |
| `plugins.*` | Go plugins | `plugins.custom.Method` |
| `widgets.*` | Widget actions | `widgets.table.user.Search` |
| `sui.*` | SUI operations | `sui.page.Build` |
| `agent.*` | AI agents | `agent.assistant.Stream` |

**Sources:** [engine/load.go:173-299](), [cmd/run.go:1-150]()

## Asset Management and Embedded Resources

Yao uses go-bindata to embed assets directly into the binary:

```mermaid
graph TB
    subgraph "Source Assets"
        CUI["CUI Frontend<br/>.tmp/data/cui/*"]
        LibSUI["LibSUI Library<br/>.tmp/data/libsui/*"]
        InitApp["Init App<br/>.tmp/data/init/*"]
        YaoData["Yao Data<br/>.tmp/data/yao/*"]
    end
    
    subgraph "Build Process"
        GoBinData["go-bindata<br/>Makefile:pack"]
        Generate["data/bindata.go<br/>155k lines"]
    end
    
    subgraph "Runtime Access"
        DataRead["data.Read(path)<br/>data/bindata.go"]
        SetupInstall["setup.Install()<br/>Extract init app"]
        SUIAssets["SUI Assets<br/>Serve static files"]
    end
    
    CUI --> GoBinData
    LibSUI --> GoBinData
    InitApp --> GoBinData
    YaoData --> GoBinData
    
    GoBinData --> Generate
    Generate --> DataRead
    DataRead --> SetupInstall
    DataRead --> SUIAssets
```

**Sources:** [data/bindata.go:1-2991](), [Makefile:pack](), [cmd/start.go:302-332]()

## Module Dependencies

Key external dependencies from [go.mod:1-173]():

### Core Framework
- `github.com/yaoapp/gou` - Core process and connector system
- `github.com/yaoapp/kun` - Logging and exception handling
- `github.com/yaoapp/xun` - Query DSL and database abstraction
- `rogchap.com/v8go` - V8 JavaScript runtime bindings

### Web Framework
- `github.com/gin-gonic/gin` - HTTP server and routing
- `github.com/gorilla/websocket` - WebSocket support
- `github.com/PuerkitoBio/goquery` - HTML parsing for SUI

### AI and ML
- `github.com/mark3labs/mcp-go` - Model Context Protocol client
- `github.com/qdrant/go-client` - Vector database client
- `github.com/neo4j/neo4j-go-driver/v5` - Graph database driver

### Data Processing
- `github.com/evanw/esbuild` - JavaScript/TypeScript compilation
- `github.com/xuri/excelize/v2` - Excel file processing
- `github.com/expr-lang/expr` - Expression evaluation

**Sources:** [go.mod:1-173]()

## Development Workflow

### Hot Reload in Development Mode

```mermaid
graph TD
    ServerStart["service.Start()<br/>cmd/start.go:229"]
    ServerStart --> CheckMode{"Development Mode?"}
    
    CheckMode -->|Yes| StartWatch["service.Watch()<br/>File watcher"]
    CheckMode -->|No| EventLoop["Event Loop"]
    
    StartWatch --> FSNotify["fsnotify.Watcher<br/>Monitor directories"]
    FSNotify --> FileChange{"File Changed?"}
    
    FileChange -->|Yes| Reload["Reload Component<br/>engine.Load()"]
    FileChange -->|No| FSNotify
    
    Reload --> NotifyClient["Notify Browser<br/>WebSocket"]
    NotifyClient --> FSNotify
    
    EventLoop --> ServeReq["Serve HTTP Requests"]
```

**Sources:** [cmd/start.go:240-247]()

## Request Handling

### HTTP Request Flow

```mermaid
graph LR
    subgraph "Entry Points"
        HTTP["HTTP Request<br/>:5099"]
    end
    
    subgraph "Routing"
        Gin["Gin Router<br/>github.com/gin-gonic/gin"]
        API["API Routes<br/>/api/*"]
        SUIRoute["SUI Routes<br/>/render/*"]
        OpenAPI["OpenAPI Routes<br/>/user/*"]
    end
    
    subgraph "Handlers"
        ProcessAPI["Process Handler<br/>process.New().Exec()"]
        SUIHandler["SUI Handler<br/>sui/api/request.go"]
        UserHandler["User Handler<br/>openapi/user/*"]
    end
    
    HTTP --> Gin
    Gin --> API
    Gin --> SUIRoute
    Gin --> OpenAPI
    
    API --> ProcessAPI
    SUIRoute --> SUIHandler
    OpenAPI --> UserHandler
```

**Sources:** [cmd/start.go:229-238]()

This overview provides the foundation for understanding Yao's architecture. Subsequent pages in this wiki provide detailed documentation for each major subsystem and operational aspect of the framework.

---

